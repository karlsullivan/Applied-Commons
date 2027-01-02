# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show sawing, trays, hanging, panels, heater wall and wiring; the others are isometric, seen from the front and the right.
New parts are orange. Also writes design/drawings/FD-002-rack.svg, FD-003-cabinet-section.svg and FD-004-wiring.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

RACK = ["post-", "runner-", "rail-", "stop-b"]
TRAYS = ["tray%d" % k for k in range(1, 7)]
BOX = ["panel-bottom", "panel-back", "panel-side", "foot-"]
HEAT = ["wall-", "fan-", "plate-", "seam"]
INSIDE = ["ledger-", "cleat-"]
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: how far to the front}
STEPS = [
    ("Saw the aspen into strips", [], [], "strips", {}),
    ("Make six trays", [], [], "tray", {}),
    ("Build the rack", [], RACK + TRAYS + ["stop-f"], "", dict({k: 560 for k in TRAYS[3:]}, **{"stop-f": 120})),
    ("Stove rack: hang it up", [], [], "hang", {}),
    ("Cabinet: saw plywood and battens", [], [], "sheets", {}),
    ("Cabinet: make six panels", [], [], "panel", {}),
    ("Cabinet: make the heater wall", [], [], "heater", {}),
    ("Cabinet: join the box and put in the heater wall", ["foot-", "panel-bottom", "panel-back", "panel-side-l"], INSIDE + HEAT + ["panel-side-r"], "", {}),
    ("Cabinet: wire it and test it open", [], [], "wiring", {}),
    ("Cabinet: top, door and rack", BOX + INSIDE + HEAT, ["panel-top", "door"] + RACK + TRAYS, "", {"door": 1150, "post-": 560, "runner-": 560, "rail-": 560, "stop-b": 560, "tray": 560}),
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


ALU, WOOL = "rgb(214,218,224)", "rgb(250,240,170)"


def note(s, x, y, lines, step, size_=12):
    for k, t in enumerate(lines):
        s.text(x, y - k * step, t, "start", size_)


def strip_plan(c, spots):
    """Step 1."""
    out = []
    plan = [("1 to 3", [("A 470", 470)] * 2, GREEN)]
    s = Sheet(40, 92, 0.4)
    s.text(0, 20, "Boards 28 x 80 x 1200. Six are ripped into three strips 24 wide, eighteen in all:", "start", 13)
    y = -52
    for n, t, cuts, col, more in ((6, "6 strips", [("A  470", 470)] * 2, GREEN, "12 A: tray sides"), (6, "6 strips", [("B  414", 414)] * 2, BLUE, "12 B: tray cross pieces"), (2, "2 strips", [("C  430", 430)] * 2, PALE, "4 C: posts"),
                                  (1, "1 strip", [("K  374", 374)] * 2, STEEL, "2 K: back stop and keeper"), (2, "2 strips", [("D  530", 530)] * 2, ASPEN, "4 D: rails"), (1, "1 strip", [("E  520", 520)] * 2, PALE, "2 E: ledgers (cabinet)")):
        s.rect(0, y, 1200, 42, "white")
        x = 0
        for label, ln in cuts:
            s.rect(x, y, ln, 42, col)
            s.text(x + ln / 2, y + 12, label, size=12)
            x += ln + 3
        s.text(1225, y + 12, "%s: %s" % (t, more), "start", 12)
        y -= 62
    y -= 20
    s.text(0, y + 20, "Two boards are ripped into four strips 17 wide. Six strips are used:", "start", 13)
    y -= 50
    s.rect(0, y, 1200, 42, "white")
    for k in range(2):
        s.rect(473 * k, y, 470, 42, BLUE)
        s.text(473 * k + 235, y + 12, "F  470", size=12)
    s.text(1225, y + 12, "12 F: runners", "start", 12)
    y -= 70
    s.text(0, y + 20, "Ninth board (cabinet): two strips 24 wide, the rest is spare", "start", 13)
    y -= 50
    s.rect(0, y, 1200, 42, "white")
    for k in range(2):
        s.rect(563 * k, y, 560, 42, GREEN)
        s.text(563 * k + 280, y + 12, "G  560", size=12)
    s.text(1225, y + 12, "2 G: wall cleats", "start", 12)
    e = Sheet(60, 560, 1.6)
    e.text(0, 46, "ends of the boards", "start", 13)
    for k in range(3):
        e.rect(27 * k, 0, 24, 28, GREEN)
        e.text(27 * k + 12, 10, "24", size=12)
    for k in range(4):
        e.rect(130 + 20 * k, 0, 17, 28, BLUE)
        e.text(130 + 20 * k + 8.5, 10, "17", size=12)
    note(e, 230, 26, ["28 is the board's thickness and stays as bought.", "Plane or sand every strip on all four sides.", "Food lies against A, B and the mesh."], 11)
    return s.out + e.out


def tray_plan(c, spots):
    """Step 2."""
    s = Sheet(60, 540, 0.9)
    s.text(0, 500, "tray from below", "start", 13)
    for x in (0, 442):
        s.rect(x, 0, 28, 470, GREEN)
    for y in (0, 442):
        s.rect(28, y, 414, 28, BLUE)
    s.rect(17, 17, 436, 436, "rgb(240,240,240)", "#777")
    for k in range(1, 22):
        s.line(17 + 20 * k - 2, 17, 17 + 20 * k - 2, 453, "#aaa", 0.5)
        s.line(17, 17 + 20 * k - 2, 453, 17 + 20 * k - 2, "#aaa", 0.5)
    for k in range(4):
        u = 22 + 142 * k
        for p in ((22, u), (448, u), (u, 22), (u, 448)):
            hole(s, p[0], p[1], 8, STEEL, RED)
    s.text(14, 235, "A", size=13)
    s.text(456, 235, "A", size=13)
    s.text(235, 8, "B", size=13)
    s.text(235, 456, "B", size=13)
    size(s, 0, -22, 470, -22, "470", 0, -16)
    size(s, 492, 0, 492, 470, "470", 6, 0, "start")
    d = Sheet(600, 240, 2.6)
    d.text(0, 56, "one corner from the side", "start", 13)
    d.rect(0, 0, 28, 24, GREEN)
    d.rect(28, 0, 80, 24, BLUE)
    d.rect(1, 10, 59, 4, STEEL)
    d.text(14, 27, "A", size=12)
    d.text(85, 15, "B", size=12)
    d.text(0, -12, "screw 4.5 x 60 and glue, 12 up", "start", 12)
    m = Sheet(600, 430, 2.6)
    m.text(0, 42, "tray on its runner", "start", 13)
    m.rect(-28, -32, 28, 62, PALE)
    m.rect(0, -28, 17, 28, BLUE)
    m.rect(2, 0, 28, 24, GREEN)
    m.rect(19, -2, 80, 2, STEEL)
    m.rect(21, -4.5, 7, 2.5, "#888")
    m.text(-14, 8, "post", size=12)
    m.text(8.5, -16, "F", size=12)
    m.text(16, 9, "A", size=12)
    m.text(36, -12, "mesh edge 17 from the outside", "start", 12)
    m.text(36, -18, "screw 22 from the outside", "start", 12)
    m.text(0, -40, "the runner touches bare wood only", "start", 12)
    return s.out + d.out + m.out


def rack_front(s, trays=True):
    """Rack from the front, foot at 0, middle at 0."""
    for g in (-1, 1):
        s.rect(-265 if g < 0 else 237, 0, 28, 430, PALE)
        for k in range(6):
            s.rect(-237 if g < 0 else 220, 30 + 60 * k, 17, 28, BLUE)
    if trays:
        for k in range(6):
            s.rect(-235, 58 + 60 * k, 470, 24, GREEN)
            s.rect(-218, 56 + 60 * k, 436, 2, STEEL)
    for z in (0, 402):
        s.rect(-265, z, 530, 28, ASPEN)


def rack_side(s):
    """Rack from the right; the front is on the right."""
    for y in (0, 446):
        s.rect(y, 0, 24, 430, PALE)
    for k in range(6):
        s.rect(24, 30 + 60 * k, 422, 28, BLUE)
        s.rect(24, 58 + 60 * k, 422, 24, GREEN)
    for y in (-24, 470):
        s.rect(y, 28, 24, 374, STEEL if y > 0 else PALE)
        for z in (0, 402):
            s.rect(y, z, 24, 28, ASPEN)


def hang_plan(c, spots):
    """Step 4."""
    out = []
    for ox, side in ((130, True), (470, False)):
        s = Sheet(ox, 585, 0.2)
        s.rect(-500, 2590, 1500, 60, "rgb(225,225,225)")
        s.rect(-500, 2470, 1500, 120, PALE) if not side else s.rect(213, 2470, 45, 120, PALE)
        s.rect(-500, 0, 1500, 0.1, "none", "#333")
        s.rect(-100, 0, 700, 800, STEEL)
        s.rect(-120, 800, 740, 30, "#888")
        s.text(250, 400, "stove", size=13)
        r = Sheet(ox + 0.2 * 15, 585 - 0.2 * 1774, 0.2) if side else Sheet(ox + 0.2 * 250, 585 - 0.2 * 1774, 0.2)
        (rack_side if side else rack_front)(r)
        if side:
            for y in (12, 458):
                r.line(y, 405, 235, 605, "#555", 2)
            r.line(235, 605, 235, 700, "#555", 2)
        else:
            for x in (-272, 272):
                r.line(x, 405, x, 700, "#555", 2)
        size(s, 720, 830, 720, 1832, "1000 or more", -20, 0, "end") if not side else None
        s.text(-100, -65, "from the side" if side else "from the front", "start", 13)
        out += s.out + r.out
    d = Sheet(760, 150, 1.5)
    d.text(-10, 46, "bolt in the post", "start", 13)
    d.rect(0, -40, 28, 75, PALE)
    d.rect(-6, -3, 48, 6, STEEL)
    d.rect(-4, -9, 2, 18, "#888")
    d.rect(28, -9, 2, 18, "#888")
    d.rect(30, -7, 4, 14, "#555")
    d.rect(34, -9, 2, 18, "#888")
    d.rect(36, -5, 6, 10, "#888")
    note(d, -10, -56, ["M6 x 50, 25 below the", "post's top, 12 from its", "edge; order: head, washer,", "post, washer, chain,", "washer, lock nut"], 10)
    e = Sheet(0, 640, 1)
    note(e, 745, 300, ["hooks 8 x 80 in the middle", "of ONE joist, 544 apart", "", "two chains of 300 meet", "in one locking carabiner", "on each hook", "", "300 or more to the flue pipe,", "more if its maker says so"], 17)
    return out + d.out + e.out


def sheet_plan(c, spots):
    """Step 5."""
    out = []
    for n, (title, parts) in enumerate((("first sheet", [(0, 0, 697, 630, "side", GREEN), (700, 0, 697, 630, "side", GREEN), (0, 633, 697, 630, "side", GREEN), (700, 633, 697, 630, "side", GREEN), (0, 1266, 560, 259, "heater wall", PALE), (563, 1266, 560, 259, "heater wall", PALE)]),
                                       ("second sheet", [(0, 0, 652, 697, "bottom", BLUE), (655, 0, 652, 697, "bottom", BLUE), (0, 700, 652, 697, "top", BLUE), (655, 700, 652, 697, "top", BLUE)]),
                                       ("third sheet", [(0, 0, 652, 744, "door", ASPEN), (655, 0, 652, 744, "door", ASPEN), (0, 747, 538, 630, "back", PALE), (541, 747, 538, 630, "back", PALE)]))):
        s = Sheet(30 + 305 * n, 355, 0.185)
        s.text(0, 1570, "plywood 6, %s" % title, "start", 13)
        s.rect(0, 0, 1525, 1525, "white")
        for x, y, w, h, t, col in parts:
            s.rect(x, y, w, h, col)
            s.text(x + w / 2, y + h / 2 + 15, t, size=12)
            s.text(x + w / 2, y + h / 2 - 65, "%d x %d" % (w, h), size=12)
        out += s.out
    b = Sheet(30, 410, 0.235)
    b.text(0, 60, "battens 45 x 45 x 3000: six of eight", "start", 13)
    y = -35
    for row in ([697] * 4, [697] * 4, [540] * 5, [540] + [562] * 4, [562] * 2 + [560] + [538] * 2, [744] * 2):
        b.rect(0, y, 3000, 62, "white")
        x = 0
        for ln in row:
            col = {697: GREEN, 540: GREEN, 562: BLUE, 560: STEEL, 538: PALE, 744: ASPEN}[ln]
            b.rect(x, y, ln, 62, col)
            b.text(x + ln / 2, y + 10, "%d" % ln, size=12)
            x += ln + 3
        y -= 105
    note(b, 3060, 10, ["697, 540: sides", "697, 562: top, bottom", "538, 540: back", "744, 562: door", "560: seam post"], 90)
    return out + b.out


def panel_plan(c, spots):
    """Step 6."""
    s = Sheet(50, 560, 0.62)
    s.text(0, 760, "frame of the door, one skin on", "start", 13)
    s.rect(0, 0, 652, 744, "white")
    s.rect(45, 45, 562, 654, WOOL)
    for x in (0, 607):
        s.rect(x, 0, 45, 744, ASPEN)
    for z in (0, 699):
        s.rect(45, z, 562, 45, ASPEN)
    for k in range(6):
        for x in (22, 630):
            hole(s, x, 22 + 140 * k, 8, STEEL, RED)
    for k in range(1, 5):
        for z in (22, 722):
            hole(s, 22 + 152 * k, z, 8, STEEL, RED)
    s.text(326, 360, "wool, pressed to 45", size=13)
    size(s, 0, -22, 652, -22, "652", 0, -24)
    size(s, -18, 0, -18, 744, "744", -6, 0, "end")
    t = Sheet(520, 200, 2.0)
    t.text(0, 72, "edge of a panel, cut", "start", 13)
    t.rect(0, 0, 130, 6, BLUE)
    t.rect(0, 51, 130, 6, BLUE)
    t.rect(0, 6, 45, 45, ASPEN)
    t.rect(45, 6, 85, 45, WOOL)
    size(t, 138, 0, 138, 57, "57", 5, 0, "start")
    note(t, 0, -12, ["skins glued and screwed, 3.5 x 30 every 150"], 9)
    e = Sheet(520, 300, 1)
    rows = [("panel", "skins", "long battens", "short between"), ("2 sides", "697 x 630", "2 of 697", "2 of 540"), ("bottom, top", "652 x 697", "2 of 697", "2 of 562"), ("back", "538 x 630", "2 of 538", "2 of 540"), ("door", "652 x 744", "2 of 744", "2 of 562")]
    for k, r in enumerate(rows):
        for x, q in zip((0, 105, 205, 315), r):
            e.text(x, -24 * k, q, "start", 13 if k else 12)
        e.line(0, -24 * k - 8, 410, -24 * k - 8, "#aaa", 0.6)
    note(e, 0, -150, ["Holes 35 across, through the finished panel, edge sealed with foil tape:", "sides: middle 75 above the lower edge and 90 from the front edge, one in each", "top: two, 120 from the front edge, 150 from each side", "back: one of 20 for the wires, 60 from the upper edge, in the middle"], 19)
    return s.out + t.out + e.out


def half_draw(s, apart=True):
    """Left half of the heater wall, seen from the back (duct side)."""
    s.rect(0, 0, 259, 560, "rgb(238,240,244)")
    s.rect(14.5, 20, 220, 400, ALU)
    s.rect(64.5, 25, 120, 120, "none", "#1b4fa0", "5 4")
    hole(s, 124.5, 85, 116, "none", "#1b4fa0")
    for z in (60, 145, 230, 315, 390):
        s.rect(74.5, z - 8, 100, 16, "#c9a24a")
    for x in (26.5, 222.5):
        for z in (35, 405):
            hole(s, x, z, 9, "white")
    s.rect(200, 300, 10, 26, "#c81e1e")
    s.rect(110, 470, 26, 10, "#c81e1e")


def heater_plan(c, spots):
    """Step 7."""
    s = Sheet(50, 582, 0.9)
    s.text(0, 575, "one half from the duct's side", "start", 13)
    half_draw(s)
    for x, z, t, a, b in ((285, 475, "air fuse 98 C, 50 above the plate", 136, 475), (285, 390, "five resistors, one below the other", 175, 390), (285, 312, "plate fuse 144 C under a clip", 210, 312), (285, 85, "fan behind the plate (blue)", 185, 85), (285, 405, "", 285, 405)):
        if t:
            s.line(a, b, x - 4, z + 3, "#666", 0.8)
            s.text(x, z, t, "start", 12)
    size(s, 14.5, 440, 234.5, 440, "220", 60, 5)
    size(s, 0, -14, 259, -14, "259", 0, -16)
    e = Sheet(600, 560, 1.35)
    e.text(-20, 375, "cut from the side, shortened", "start", 13)
    e.rect(110, 0, 6, 350, BLUE)
    e.rect(85, 25, 25, 120, "rgb(120,120,125)")
    e.rect(47, 20, 3, 320, ALU)
    for z in (60, 145, 230, 315):
        e.rect(31, z - 8, 16, 16, "#c9a24a")
    for z in (35, 325):
        e.rect(50, z - 3, 60, 6, STEEL)
    e.rect(-6, 0, 6, 350, BLUE)
    for z in (70, 90, 110):
        e.line(150, z, 118, z, RED, 1.6)
        shape(e, [(118, z), (126, z + 4), (126, z - 4)], RED, RED)
    for x in (20, 70):
        e.line(x, 235, x, 270, RED, 1.6)
        shape(e, [(x, 275), (x - 4, 266), (x + 4, 266)], RED, RED)
    size(e, 50, -12, 110, -12, "60", 0, -14)
    size(e, 0, -12, 47, -12, "47", 0, -14)
    e.text(-10, 180, "back wall", "end", 12)
    e.text(122, 300, "heater wall", "start", 12)
    e.text(122, 205, "steel spacers M5,", "start", 12)
    e.text(122, 194, "60 long, four a plate", "start", 12)
    e.text(154, 86, "air from", "start", 12)
    e.text(154, 76, "below the rack", "start", 12)
    return s.out + e.out


def wiring_plan(c, spots):
    """Step 9 and drawing FD-004."""
    s = Sheet(0, 640, 1)
    w = lambda pts, col="#333", th=1.6: [s.line(a[0], a[1], b[0], b[1], col, th) for a, b in zip(pts, pts[1:])]

    def dot(x, y, col="#333"):
        hole(s, x, y, 6, col, col)

    def part(x, y, h, t, lines, fill="white", wide=22):
        s.rect(x - wide / 2, y, wide, h, fill)
        if t:
            s.text(x, y + h / 2 - 4, t, size=12)
        for k, q in enumerate(lines):
            s.text(x + wide / 2 + 5, y + h / 2 + 2 - 13 * k, q, "start", 11)
    top, low = 560, 90
    w([(190, top), (880, top)], RED, 2.4)
    w([(190, low), (880, low)], "#1b4fa0", 2.4)
    s.text(885, top + 8, "+24 V", "end", 13)
    s.text(885, low - 18, "0 V (joined to mains earth in the adapter)", "end", 13)
    s.rect(30, 250, 120, 120, STEEL)
    for k, t in enumerate(("adapter", "24 V, 280 W", "plug C6P", "1 2 3: +", "4 5 6: 0 V")):
        s.text(90, 350 - 21 * k, t, size=13)
    w([(150, 330), (190, 330), (190, top)], RED, 2.4)
    w([(150, 280), (190, 280), (190, low)], "#1b4fa0", 2.4)
    for x, t in ((240, "fan"), (300, "fan")):
        w([(x, top), (x, 345)], RED)
        hole(s, x, 325, 40, "white", "#333")
        s.text(x, 321, t, size=12)
        w([(x, 305), (x, low)], "#1b4fa0")
        dot(x, top, RED)
        dot(x, low, "#1b4fa0")
    x = 430
    dot(x, top, RED)
    w([(x, top), (x, 500)], RED)
    dot(x, 500)
    w([(x, 500), (x - 18, 470)], "#333", 2.4)
    for a in (x - 35, x, x + 35):
        hole(s, a, 464, 6, "white", "#333")
    s.text(x + 14, 500, "switch S1", "start", 12)
    s.text(x + 14, 487, "herbs / off / fruit", "start", 11)
    w([(x - 35, 461), (x - 35, 420)])
    w([(x + 35, 461), (x + 35, 420)])
    part(x - 35, 380, 40, "", [], GREEN, 40)
    part(x + 35, 380, 40, "", [], GREEN, 40)
    for a, t in ((x - 35, "45"), (x + 35, "60")):
        s.text(a, 402, t + " C", size=12)
        s.text(a, 388, "opens", size=11)
        w([(a, 380), (a, 350)])
    w([(x - 35, 350), (x + 35, 350)])
    w([(x, 350), (x, 290)])
    dot(x, 310)
    part(x, 240, 50, "", [], "white", 46)
    s.text(x, 268, "relay", size=12)
    s.text(x, 253, "coil K1", size=12)
    w([(x, 240), (x, low)], "#1b4fa0")
    dot(x, low, "#1b4fa0")
    dot(x, 220, "#1b4fa0")
    w([(x, 310), (x + 50, 310), (x + 50, 275)])
    w([(x + 50, 255), (x + 50, 220), (x, 220)], "#1b4fa0")
    shape(s, [(x + 50, 275), (x + 41, 256), (x + 59, 256)], "white")
    s.line(x + 41, 276, x + 59, 276, "#333", 2)
    s.text(x + 62, 264, "1N4007,", "start", 11)
    s.text(x + 62, 251, "ring to +", "start", 11)
    x = 680
    dot(x, top, RED)
    w([(x, top), (x, 525)], RED, 2.4)
    dot(x, 525)
    w([(x, 525), (x + 16, 498)], "#333", 2.6)
    dot(x, 495)
    s.text(x + 22, 512, "contact of K1, 20 A", "start", 12)
    w([(x, 495), (x, 470)], RED, 2.4)
    w([(600, 470), (760, 470)], RED, 2.4)
    for a, t in ((600, "left"), (760, "right")):
        w([(a, 470), (a, 440)], RED)
        part(a, 405, 35, "", ["plate fuse", "144 C"], "rgb(250,200,200)", 16)
        w([(a, 405), (a, 380)], RED)
        part(a, 345, 35, "", ["air fuse", "98 C"], "rgb(250,200,200)", 16)
        w([(a, 345), (a, 310)], RED)
        w([(a - 48, 310), (a + 48, 310)], RED)
        for k in range(5):
            b = a - 48 + 24 * k
            w([(b, 310), (b, 290)], RED, 1)
            s.rect(b - 6, 230, 12, 60, "#e3c680")
            w([(b, 230), (b, 210)], "#1b4fa0", 1)
        w([(a - 48, 210), (a + 48, 210)], "#1b4fa0")
        w([(a, 210), (a, low)], "#1b4fa0")
        dot(a, low, "#1b4fa0")
        s.text(a, 190, "", size=12)
        s.text(a + 8, 175, "%s plate: 5 x 27 ohm," % t, "start", 11)
        s.text(a + 8, 162, "4.4 A, 107 W", "start", 11)
    s.text(40, 50, "Thick lines 1.5 mm2, others 0.5 mm2, silicone insulated inside the cabinet. In the switch box behind the cabinet: S1, K1, diode, terminals.", "start", 12)
    return s.out


def sheet_rack(c):
    """Drawing FD-002."""
    s = Sheet(290, 560, 0.82)
    rack_front(s)
    size(s, -265, -18, 265, -18, "530", 0, -20)
    size(s, -285, 0, -285, 430, "430", -6, 0, "end")
    size(s, 285, 358, 285, 418, "60", 6, -4, "start")
    size(s, -220, 450, 220, 450, "440 between the runners", 0, 6)
    s.text(0, 482, "from the front, keeper taken off", size=13)
    r = Sheet(570, 560, 0.72)
    rack_side(r)
    size(r, -24, -20, 494, -20, "518", 0, -22)
    r.text(235, 462, "from the right; keeper (grey) in front", size=13)
    return s.out + r.out


def sheet_cabinet(c):
    """Drawing FD-003: cut from front to back, seen from the right, front on the right."""
    s = Sheet(170, 620, 0.68)
    for x, z, w, h in ((-57, 0, 697, 57), (-57, 687, 697, 57), (-57, 57, 57, 630), (640, 0, 57, 744)):
        s.rect(x, z + 28, w, h, WOOL)
        s.rect(x, z + 28, w, h, "none", "#333")
    for x in (-37, 550):
        s.rect(x, 0, 70, 28, ASPEN)
    f = 85
    s.rect(110, f, 6, 560, BLUE)
    s.rect(85, f + 25, 25, 120, "rgb(120,120,125)")
    s.rect(47, f + 20, 3, 400, ALU)
    for z in (60, 145, 230, 315, 390):
        s.rect(31, f + z - 8, 16, 16, "#c9a24a")
    s.rect(118, f + 122, 520, 28, PALE)
    r = Sheet(170 + 0.68 * 143, 620 - 0.68 * (f + 150), 0.68)
    rack_side(r)
    hole(s, 550, f + 75, 35)
    s.rect(502.5, f + 630, 35, 57, "white", RED)
    out = s.out + r.out
    a = Sheet(170, 620, 0.68)

    def arrow(pts):
        for p, q in zip(pts, pts[1:]):
            a.line(p[0], p[1], q[0], q[1], RED, 2)
        (x0, y0), (x1, y1) = pts[-2:]
        d = math.atan2(y1 - y0, x1 - x0)
        shape(a, [(x1 + 6 * math.cos(d), y1 + 6 * math.sin(d)), (x1 + 8 * math.cos(d + 2.5), y1 + 8 * math.sin(d + 2.5)), (x1 + 8 * math.cos(d - 2.5), y1 + 8 * math.sin(d - 2.5))], RED, RED)
    arrow([(75, f + 430), (75, f + 590), (200, f + 608)])
    arrow([(300, f + 608), (420, f + 595)])
    arrow([(480, f + 90), (330, f + 75), (190, f + 85), (135, f + 85)])
    arrow([(520, f + 640), (520, f + 720)])
    for x, z, t, p, q in ((720, 700, "exhaust in the top, 2 x 35, flap", 535, 775), (720, 640, "door, seal all round", 690, 640), (720, 420, "rack with six trays", 610, 420), (720, 150, "fresh air, 35 in each side", 565, 160), (720, 90, "ledger", 600, 220)):
        a.line(p, q, x - 5, z + 4, "#666", 0.8)
        a.text(x, z, t, "start", 12)
    for x, z, t, p, q in ((-75, 560, "heater plate", 47, 440), (-75, 330, "resistors", 31, 315), (-75, 220, "fan", 90, 190), (-75, 660, "heater wall", 112, 620)):
        a.line(p, q, x + 5, z + 4, "#666", 0.8)
        a.text(x, z, t, "end", 12)
    size(a, -57, -18, 697, -18, "754", 0, -24)
    size(a, 0, 800, 640, 800, "640 inside", 0, 6)
    a.text(720, 560, "red: way of the air, up behind", "start", 12)
    a.text(720, 540, "the wall, down through the trays", "start", 12)
    return out + a.out


PLANS = {"strips": strip_plan, "tray": tray_plan, "hang": hang_plan, "sheets": sheet_plan, "panel": panel_plan, "heater": heater_plan, "wiring": wiring_plan}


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
            far = [d for k, d in apart.items() if i.startswith(k)]
            verts = [[-a, -b - (far[-1] if far else 0), h] for a, b, h in verts]  # turned round: front and right face the reader
            steel = any(k in p["material"] for k in ("steel", "plastic", "aluminium"))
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
    page("FD-002 Rack with trays", sheet_rack(c), "Dimensions in mm.", "design/drawings/FD-002-rack.svg")
    page("FD-003 Cabinet, cut from front to back", sheet_cabinet(c), "Dimensions in mm.", "design/drawings/FD-003-cabinet-section.svg", 960, 680)
    page("FD-004 Wiring of the cabinet", wiring_plan(c, spots), "24 V DC.", "design/drawings/FD-004-wiring.svg")
    print("wrote %d step drawings, FD-002 to FD-004" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
