# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show cutting, drilling and bending; the others are isometric. New parts are orange. Also writes
design/drawings/WH-002-parts.svg (cheek, stirrup and pole on one sheet).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

LEFT = ["cheek-l", "pack-l"]
CORE = ["block", "cheek-r", "pack-r"]
WHEEL = ["disc-", "bearing-", "tube-", "spacer-", "axle"]
STIRRUP = ["leg-", "sole", "pivot", "stop"]
POLE = ["pole", "polepin", "lock", "grip"]
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: shift across}
STEPS = [
    ("Saw plywood, wood, rod and flat bar", [], [], "cut", {}),
    ("Make the wheel", [], [], "wheel", {}),
    ("Drill the cheeks", [], [], "cheek", {}),
    ("Make pole and grip", [], [], "pole", {}),
    ("Make the stirrup", [], [], "stirrup", {}),
    ("Close the cheeks round the wheel", [], LEFT + CORE + WHEEL, "", {"cheek-l": -230, "pack-l": -230, "axle": 0, "spacer-1": -70}),
    ("Hang the stirrup", LEFT + CORE + WHEEL, STIRRUP, "", {}),
    ("Fit the pole", LEFT + CORE + WHEEL + STIRRUP, POLE, "", {}),
]
#: Corners of a cheek, from its front end and its lower edge: two are cut off.
CHEEK = [(0, 0), (525, 0), (625, 85), (625, 190), (225, 190), (0, 100)]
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


def cut_plan(c, spots):
    """Step 1: every length of stock."""
    s = Sheet(40, 275, 0.52)
    s.text(0, 412, "birch plywood 18: a strip 385 wide off a sheet of 1525 x 1525", "start", 13)
    s.rect(0, 0, 1525, 385, "white")
    for z in (0, 194):
        shape(s, [(x, z + y) for x, y in CHEEK], PALE)
        s.text(340, z + 85, "A  cheek 625 x 190")
    for x in (629, 993):
        s.rect(x, 12, 360, 360, BLUE)
        s.text(x + 180, 185, "B  360 x 360")
    for x in (1357, 1421):
        for z in (0, 159):
            s.rect(x, z, 60, 155, GREEN)
            s.text(x + 30, z + 70, "C")
    s.text(1420, 340, "C  60 x 155", size=12)
    y = -110

    def row(name, stock, scale, pieces, h):
        nonlocal y
        s.text(0, y + 12, name, "start", 13)
        s.rect(0, y - h, stock * scale, h, "white")
        x = 0
        for ln, label, fill in pieces:
            s.rect(x, y - h, ln * scale, h, fill)
            s.text(x + ln * scale / 2, y - h / 2 - 9, label, size=12)
            x += ln * scale + 4
        y -= h + 80
    row("spruce 45 x 95 x 2700; F then ripped to 45 x 45, one half stays over", 2700, 0.56, [(1170, "D  pole 1170", PALE), (155, "E 155", GREEN), (500, "F  500", BLUE)], 60)
    row("threaded rod M12 x 1000", 1000, 1.5, [(159, "159", GREEN), (198, "198", PALE), (198, "198", PALE)] + [(116, "116", BLUE)] * 3, 45)
    row("flat bar 40 x 4", 1000, 1.5, [(695, "G  695", STEEL)], 60)
    row("steel tube 16 (drawn eight times as long)", 100, 8, [(16, "16", STEEL), (4.5, "", STEEL), (4.5, "", STEEL)], 45)
    s.text(300, y + 100, "one of 16, two rings of 5 filed to 4.5", "start", 12)
    return s.out


def wheel_plan(c, spots):
    """Step 2: the wheel from the side, its hub cut through."""
    s = Sheet(200, 310, 0.92)
    hole(s, 0, 0, 350, PALE, "#333")
    hole(s, 0, 0, 32)
    hole(s, 0, 0, 22)
    s.text(0, 100, "face grain of the two")
    s.text(0, 84, "discs crossed")
    size(s, -175, -190, 175, -190, "350", 0, -18)
    z = Sheet(610, 300, 6.2)
    for lo, hi in ((11, 32), (-32, -11)):
        z.rect(-18, lo, 18, hi - lo, PALE)
        z.rect(0, lo, 18, hi - lo, BLUE)
    for x in (-18, 8):
        z.rect(x, -16, 10, 32, "white", RED)
        z.rect(x, 6, 10, 10, STEEL)
        z.rect(x, -16, 10, 10, STEEL)
    z.rect(-8, -8, 16, 16, "rgb(235,235,200)")
    z.rect(-22.5, -8, 4.5, 16, "rgb(235,235,200)")
    z.rect(18, -8, 4.5, 16, "rgb(235,235,200)")
    z.rect(-27, -6, 54, 12, "rgb(225,227,230)")
    z.text(0, -1, "rod M12", size=12)
    z.text(0, 34, "hub cut through, enlarged", size=13)
    z.text(24, 12, "bearing in a seat", "start", 12)
    z.text(24, 9.5, "32 wide, 10 deep", "start", 12)
    z.text(24, -11, "ring 4.5", "start", 12)
    z.line(23.5, -10, 20.5, -7, "#666")
    z.text(24, -17, "tube 16 long between", "start", 12)
    z.text(24, -19.5, "the bearings, in a", "start", 12)
    z.text(24, -22, "hole of 22", "start", 12)
    z.line(23.5, -17, 2, -7, "#666")
    size(z, -18, -35, 18, -35, "36", 0, -2.6)
    size(z, -22.5, -40, 22.5, -40, "45", 0, -2.6)
    return s.out + z.out


def cheek_draw(s, c):
    shape(s, CHEEK, PALE)
    s.rect(315, 0, 60, 155, "none", "#555", "6 4")
    s.rect(297.5, 0, 95, 155, "none", "#1b4fa0", "3 3")
    hole(s, 45, 60, 12)
    for z in (30, 50, 70, 90, 110, 130):
        hole(s, 345, z, 12)
    hole(s, 475, 50, 12)
    for k in (1, 2, 3):
        a = math.radians(c["angle_%d" % k])
        hole(s, 475 + 150 * math.cos(a), 50 + 150 * math.sin(a), 12)
    s.text(45, 74, "axle", size=12)
    s.text(45, 32, "45 | 60", size=12)
    s.text(475, 64, "pole", size=12)
    s.text(475, 22, "475 | 50", size=12)
    s.text(306, 196, "x = 345", size=12)
    s.text(288, 122, "stop rod", "end", 12)
    s.text(288, 106, "90 | 110 | 130", "end", 12)
    s.text(288, 62, "stirrup pivot", "end", 12)
    s.text(288, 46, "30 | 50 | 70", "end", 12)
    s.text(552, 160, "lock", "end", 12)
    s.text(645, 176, "567 | 168", "start", 12)
    s.text(645, 158, "582 | 155", "start", 12)
    s.text(645, 140, "595 | 140", "start", 12)
    for x, z, tz in ((573, 168, 180), (588, 155, 162), (601, 140, 144)):
        s.line(x, z, 642, tz, "#666", 0.8)
    size(s, 0, -22, 625, -22, "625", 0, -18)
    size(s, 525, -8, 625, -8, "", 0, 0)
    s.text(575, 4, "100", size=11)
    size(s, 640, 0, 640, 85, "85", 6, -4, "start")
    size(s, -14, 0, -14, 100, "100", -6, -4, "end")
    size(s, -52, 0, -52, 190, "190", -6, -4, "end")
    s.text(100, 150, "225", size=12)


def cheek_plan(c, spots):
    """Step 3: holes of a cheek, packers and screws."""
    s = Sheet(110, 330, 1.12)
    s.text(-52, 235, "right cheek from outside, wheel to the left. Holes of 12, measured from the front end | from the lower edge", "start", 13)
    cheek_draw(s, c)
    s.text(-52, -72, "Broken black line: two packers C glued on, outside. Blue: middle block E, inside.", "start", 13)
    z = Sheet(110, 560, 1.12)
    z.text(-52, 118, "screws through the cheeks into the block, clear of the packers", "start", 13)
    for x0, zs, t in ((0, (20, 130), "right cheek: 306 and 384 | 20 and 130"), (330, (40, 110), "left cheek: 306 and 384 | 40 and 110")):
        q = Sheet(z.ox + 1.12 * x0, z.oy, 0.62)
        q.rect(0, 0, 95, 155, "none", "#1b4fa0", "3 3")
        q.rect(17.5, 0, 60, 155, GREEN)
        for x in (8.5, 86.5):
            for h in zs:
                hole(q, x, h, 7)
        q.text(110, 70, t, "start", 12)
        z.out += q.out
    return s.out + z.out


def pole_draw(s, c):
    at = 35 + c["grip_at"]
    s.rect(0, 0, c["pole_l"], 95, PALE)
    s.rect(at - 22.5, 80, 45, 16, "white", RED)
    for x in (35, 185):
        hole(s, x, 47.5, 12)
        s.text(x, 105, "%.4g" % x, size=12)
    s.line(at - 6, 0, at - 6, 80, RED)
    s.line(at + 6, 0, at + 6, 80, RED)
    s.text(at, 105, "%.4g" % at, size=12)
    s.text(at - 35, 60, "notch 45 wide, 15 deep", "end", 12)
    s.text(at - 35, 20, "hole 12 through its middle", "end", 12)
    s.text(35, 14, "pole's lower end", "start", 12)
    size(s, 0, -22, c["pole_l"], -22, "%.4g" % c["pole_l"], 0, -26)


def pole_plan(c, spots):
    """Step 4: pole and grip."""
    s = Sheet(50, 200, 0.7)
    s.text(0, 135, "pole D from the side, upper face up. Holes of 12 in the middle of the height", "start", 13)
    pole_draw(s, c)
    z = Sheet(190, 460, 1.1)
    z.text(-125, 75, "grip F from above", "start", 13)
    z.rect(0, 0, 500, 45, BLUE)
    for x in (0, 370):
        z.rect(x, 4, 130, 37, "rgb(235,244,248)")
        z.text(x + 65, 17, "rounded", size=12)
    hole(z, 250, 22.5, 12)
    size(z, 0, -14, 250, -14, "250", 0, -16)
    size(z, 370, -14, 500, -14, "130", 0, -16)
    q = Sheet(330, 580, 1.4)
    for x, t in ((0, "1: 45 square"), (110, "2: corners off, 13 wide"), (220, "3: round it to about 38")):
        if x == 0:
            q.rect(0, 0, 45, 45, BLUE)
        elif x == 110:
            shape(q, [(x + a, b) for a, b in ((13, 0), (32, 0), (45, 13), (45, 32), (32, 45), (13, 45), (0, 32), (0, 13))], BLUE)
        else:
            hole(q, x + 22, 22, 39, BLUE, "#333")
        q.text(x + 22, -14, t, size=12)
    return s.out + z.out + q.out


def stirrup_draw(s, c):
    s.rect(0, 0, 695, 40, STEEL)
    for x in (18, 677):
        hole(s, x, 20, 24)
    for x in (78, 617):
        hole(s, x, 20, 12.5)
    for x in (265, 274, 421, 430):
        s.line(x, -6, x, 46, "#1b4fa0", 1.2)
        s.text(x + (-6 if x in (265, 421) else 6), 52, "%d" % x, "end" if x in (265, 421) else "start", 12)
    for y in (0, 34):
        s.rect(276, y, 143, 6, "white", RED)
    s.text(347, 15, "grind both edges", size=12)
    s.text(18, -16, "18", size=12)
    s.text(78, -16, "78", size=12)
    s.text(677, -16, "677", size=12)
    s.text(617, -16, "617", size=12)


def stirrup_plan(c, spots):
    """Step 5: the flat bar before and after bending."""
    s = Sheet(60, 170, 1.12)
    s.text(0, 85, "G before bending, upper side: 40 x 4 x 695. Holes 24 at 18 and 677, 12.5 at 78 and 617. Blue: bends begin and end", "start", 13)
    stirrup_draw(s, c)
    z = Sheet(150, 560, 1.15)
    z.text(-60, 292, "bent, from behind", "start", 13)
    shape(z, [(0, 273), (4, 273), (4, 4), (159, 4), (159, 273), (163, 273), (163, 0), (0, 0)], STEEL)
    for h in (255, 195):
        z.line(-8, h, 171, h, RED, 1.2)
    z.text(82, 260, "stop rod", size=12)
    z.text(82, 200, "pivot rod", size=12)
    size(z, 4, 60, 159, 60, "155 inside", 0, 8)
    size(z, 182, 0, 182, 195, "195", 6, -4, "start")
    size(z, 182, 195, 182, 255, "60", 6, -4, "start")
    size(z, 0, -14, 163, -14, "163", 0, -15)
    q = Sheet(520, 500, 7)
    q.text(0, 22, "the blade cut through, enlarged", "start", 13)
    shape(q, [(0, 0), (40, 0), (34, 3.5), (34, 4), (6, 4), (6, 3.5)], STEEL, RED)
    q.text(20, 6, "upper side", size=12)
    q.text(20, -4, "underside stays flat", size=12)
    size(q, 0, 8, 6, 8, "6", 0, 1.2)
    q.text(-1, -8, "file to a sharp edge of 30 degrees, front and rear", "start", 12)
    return s.out + z.out + q.out


def sheet_two(c):
    """Drawing WH-002: cheek, pole and stirrup together."""
    a = Sheet(110, 290, 1.0)
    cheek_draw(a, c)
    a.text(-52, 225, "cheek A, two alike; holes of 12 from the front end | from the lower edge", "start", 13)
    b = Sheet(60, 470, 0.68)
    b.text(0, 135, "pole D", "start", 13)
    pole_draw(b, c)
    d = Sheet(60, 620, 1.1)
    d.text(0, 72, "stirrup G, flat", "start", 13)
    stirrup_draw(d, c)
    return a.out + b.out + d.out


PLANS = {"cut": cut_plan, "wheel": wheel_plan, "cheek": cheek_plan, "pole": pole_plan, "stirrup": stirrup_plan}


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
            y = min(a[1] for a in verts)
            if i.startswith("cheek"):
                verts, faces = prism([(a - c["nose"], b + c["cheek_z"]) for a, b in CHEEK], y, c["ply"])
            if i.startswith("disc"):
                r = c["wheel_d"] / 2
                verts, faces = prism([(r * math.cos(k * math.pi / 18), r + r * math.sin(k * math.pi / 18)) for k in range(36)], y, c["ply"])
            for k, dy in apart.items():
                if i.startswith(k):
                    verts = [[a, b + dy, h] for a, b, h in verts]
            if i in ("axle", "pivot", "stop", "polepin", "lock") and not apart:  # the end that shows: nut and rod
                face = -c["inner"] / 2 - c["bar_t"] if i in ("pivot", "stop") else -c["gap"] / 2 - c["ply"]
                cx, cz = (sum(a[k] for a in p["vertices"]) / len(p["vertices"]) for k in (0, 2))
                verts, faces = prism([(cx + 11 * math.cos(k * math.pi / 3), cz + 11 * math.sin(k * math.pi / 3)) for k in range(6)], face - 15, 15)
            steel = "steel" in p["material"] or p["material"] == "bought"
            shapes.append({"id": i, "verts": verts, "faces": faces, "colour": ORANGE if fresh else GREY if steel else WOOD})
        body = []
        if shapes:
            shapes = arrange(shapes)
            if any(s["id"] == "grip" for s in shapes):  # let into the pole: drawn over it
                top = [s for k in ("pole", "grip") for s in shapes if s["id"] == k]
                last = [s for s in shapes if s["id"] in ("cheek-l", "lock", "polepin", "axle", "pivot", "stop", "leg-l") or s["id"].startswith("pack-l")]
                shapes = [s for s in shapes if s not in top and s not in last and s["id"] != "griprod"] + top + last
            pts = [flat(p) for s in shapes for p in s["verts"]]
            lo, hi = [min(p[k] for p in pts) for k in (0, 1)], [max(p[k] for p in pts) for k in (0, 1)]
            scale = min(1.1, 840 / (hi[0] - lo[0]), 520 / (hi[1] - lo[1]))
            ox, oy = 480 - scale * (lo[0] + hi[0]) / 2, 330 - scale * (lo[1] + hi[1]) / 2
            for s in shapes:
                for normal, _, q in s["planes"]:
                    if -normal[0] - normal[1] + normal[2] > 0.01:
                        light = 0.72 + 0.28 * max(0, normal[2]) + 0.1 * max(0, -normal[1])
                        rgb = "rgb(%d,%d,%d)" % tuple(min(255, int(k * light)) for k in s["colour"])
                        body.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.9" stroke-linejoin="round"/>' % (
                            " ".join("%.1f,%.1f" % (ox + scale * flat(p)[0], oy + scale * flat(p)[1]) for p in q), rgb))
        if mode:
            body += PLANS[mode](c, spots)
        page("Step %d: %s" % (n, title), body, "Dimensions in mm." if mode else "New parts in orange.", "construction/figures/step-%d.svg" % n)
    page("WH-002 Cheek, pole, stirrup", sheet_two(c), "Dimensions in mm.", "design/drawings/WH-002-parts.svg", 960, 700)
    print("wrote %d step drawings and WH-002" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
