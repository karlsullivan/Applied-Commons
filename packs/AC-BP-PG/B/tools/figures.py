# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show cutting, wiring and the cable; the others are isometric. New parts are orange. Also writes
design/drawings/PG-002-wiring.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

BENCH = ["bench-"]
POSTS = ["post-", "block-", "rod-"]
LAMP = ["batten-", "bar-", "fin-", "strip-"]
TRAY = ["foot-", "side-", "endb-", "xps"]
# title, parts in place, new parts, flat drawing
STEPS = [
    ("Saw wood, angles and rods", [], [], "cut"),
    ("Drill the posts, slot the battens", [], [], "holes"),
    ("Bolt the posts to the bench", BENCH, POSTS, ""),
    ("Make six light bars", [], [], "bar"),
    ("Assemble and wire the lamp", [], LAMP, "over"),
    ("Build the tray", [], TRAY, ""),
    ("Lay the heating cable", [], [], "cable"),
    ("Wire the tray and the adapters", [], [], "wiring"),
    ("Hang the lamp and set it going", BENCH + POSTS, LAMP + TRAY + ["sand", "seed-", "pin-"], ""),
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


PALE, BLUE, GREEN, RED = "rgb(248,225,190)", "rgb(205,228,236)", "rgb(214,232,205)", "#c81e1e"


def cut_plan(c, spots):
    """Step 1: every length of stock."""
    s = Sheet(40, 600, 0.2)
    y = 2560

    def row(name, stock, pieces, h=130):
        nonlocal y
        s.text(0, y + h + 25, name, "start", 13)
        s.rect(0, y, stock, h, "white")
        x = 0
        for ln, label, fill in pieces:
            s.rect(x, y, ln, h, fill)
            if label:
                s.text(x + ln / 2, y + h / 2 - 22, label, size=12)
            x += ln + 4
        y -= h + 130
    post = [(c["post_l"], "N  %.4g" % c["post_l"], PALE)] * 2
    row("battens 45 x 45 x 3000, two like this", 3000, post)
    row("third batten", 3000, [(c["batten_l"], "O  %.4g" % c["batten_l"], BLUE)] * 2 + [(95, "R" if i == 3 else "", GREEN) for i in range(8)])
    long, short = c["tray_l"] + 2 * c["side_t"], c["tray_w"]
    row("board 22 x 100 x 4200", 4200, [(long, "S  %.4g" % long, PALE)] * 2 + [(short, "T  %.4g" % short, BLUE)] * 2)
    row("second board", 4200, [(short + 2 * c["side_t"], "V  %.4g" % (short + 2 * c["side_t"]), GREEN)] * 4)
    row("aluminium angle 30 x 15 x 2600, six like this", 2600, [(spots["BAR_L"], "Q  %.4g" % spots["BAR_L"], BLUE)])
    row("threaded rod M8, 1000 long, two like this (drawn three times as long)", 3000, [(3 * c["rod_l"], "160", PALE)] * 4 + [(3 * c["pin_l"], "115", GREEN)] * 2, 80)
    y -= 520
    s.text(0, y + 625, "insulation board 600 x 2500 x 50: cut the rebates off, then W", "start", 13)
    s.rect(0, y, 2500, 600, "white")
    s.rect(15, y + 27, c["tray_l"], c["tray_w"], PALE)
    s.text(640, y + 280, "W  %.4g x %.4g" % (c["tray_l"], c["tray_w"]))
    return s.out


def hole_plan(c, spots):
    """Step 2: post, batten, block."""
    s = Sheet(50, 170, 0.56)
    s.rect(0, 0, c["post_l"], 45, PALE)
    foot = 155

    def hole(sh, x, y, d):
        a, b = sh.at(x, y)
        sh.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="white" stroke="%s" stroke-width="1.4"/>' % (a, b, sh.k * d / 2 + 1, RED))
    for x in (47.5, 602.5):
        hole(s, x, 22.5, 9)
        s.text(x, 62, "%.4g" % x, size=12)
    for i in range(int(c["holes"])):
        x = c["hole_1"] + i * c["hole_step"] - foot
        hole(s, x, 22.5, 10)
        s.text(x, 62, "%.4g" % x, size=12)
    s.text(0, -35, "post N, make four. From the foot: 2 rod holes of 9, 6 pin holes of 10, all in the middle of the width", "start", 13)
    z = Sheet(50, 330, 1.1)
    z.rect(0, 0, c["batten_l"], 45, BLUE)
    off = (780 - c["batten_l"]) / 2
    for k in range(1, 7):
        x = c["bar_%d" % k] - off
        z.rect(x - 0.6, -1, 2.6, 17, "white", RED)
        z.text(x, -16, "%.4g" % x, size=12)
    for x in (spots["PIN_Y"] - off, c["batten_l"] - spots["PIN_Y"] + off):
        hole(z, x, 22.5, 10)
        z.text(x, 52, "%.4g" % x, size=12)
    z.text(0, -40, "batten O, make two. From the left end: 6 slots, 16 deep, from below; 2 pin holes of 10", "start", 13)
    z.text(0, -54, "Bar lies to the right of its slot. The second batten is the same, not mirrored.", "start", 13)
    q = Sheet(50, 540, 1.1)
    q.rect(0, 0, 95, 45, GREEN)
    hole(q, 47.5, 22.5, 9)
    q.text(0, -20, "block R, 95 long, make eight: hole of 9 in the middle", "start", 13)
    return s.out + z.out + q.out


def bar_plan(c, spots):
    """Step 4: one bar from below and its left end."""
    s = Sheet(40, 190, 0.48)
    ln = spots["BAR_L"]
    s.rect(0, 0, ln, 60, "rgb(150,152,155)")
    e = (ln - c["strip_l"]) / 2
    s.rect(e, 20, c["strip_l"], 20, "rgb(255,244,190)", RED)
    s.text(ln / 2, 80, "light bar Q from below, 1790 long (drawn twice as wide)")
    s.text(ln / 2, -35, "strip 1700 in the middle, 45 free at both ends")
    z = Sheet(60, 470, 3.6)
    z.rect(0, 0, 200, 30, "rgb(150,152,155)")
    z.rect(45, 10, 155, 10, "rgb(255,244,190)", RED)
    for x in range(50, 192, 9):
        z.rect(x + 4, 13.5, 3, 3, "white", "#a80")
    z.line(45, 18, 20, 24, RED, 3)
    z.line(20, 24, -10, 24, RED, 3)
    z.line(45, 12, 20, 6, "#111", 3)
    z.line(20, 6, -10, 6, "#111", 3)
    z.rect(35, 7, 14, 16, "none", "#333", "4 3")
    a, b = z.at(12, 15)
    z.out.append('<circle cx="%.1f" cy="%.1f" r="7" fill="white" stroke="#333"/>' % (a, b))
    z.text(35, 42, "screw hole 4, 17 from the end", "start", 13)
    z.text(110, 33, "varnish over strip and joint", "start", 13)
    z.text(-8, 33, "+ red with white", "start", 12)
    z.text(-8, -8, "- black with the fourth", "start", 12)
    z.text(52, -8, "shrink tube over the soldered end", "start", 12)
    z.text(0, -20, "left end, enlarged. Alarm cable: two cores twisted together for each pole", "start", 13)
    return s.out + z.out


def cable_plan(c, spots):
    """Step 7: rows of the heating cable, seen from above."""
    s = Sheet(60, 440, 0.6)
    L, W, n, p, r = c["tray_l"], c["tray_w"], int(c["runs"]), c["pitch"], c["run_l"]
    s.rect(-22, -22, L + 44, W + 44, PALE)
    s.rect(0, 0, L, W, "rgb(250,246,225)")
    y0, x0 = (W - (n - 1) * p) / 2, (L - r) / 2
    path = []
    for i in range(n):
        y = y0 + i * p
        a, b = (x0 + 15, x0 + r - 15) if i % 2 == 0 else (x0 + r - 15, x0 + 15)
        path.append("%s%.1f,%.1f L%.1f,%.1f" % (("M",) + s.at(a, y) + s.at(b, y)) if i == 0 else "L%.1f,%.1f" % s.at(b, y))
        if i < n - 1:
            path.append("A%.1f,%.1f 0 0 %d %.1f,%.1f" % (s.k * p / 2, s.k * p / 2, 0 if i % 2 == 0 else 1, *s.at(b, y + p)))
    s.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="2.2"/>' % (" ".join(path), RED))
    s.out.append('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f" fill="none" stroke="%s" stroke-width="2.2"/>' % (*s.at(x0 + 15, y0), *s.at(12, y0), *s.at(-60, y0 - 5), RED))
    s.out.append('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f" fill="none" stroke="%s" stroke-width="2.2"/>' % (*s.at(x0 + 15, y0 + (n - 1) * p), *s.at(10, y0 + (n - 1) * p - 12), *s.at(10, y0 + 24), *s.at(-60, y0 + 24), RED))
    s.rect(-75, y0 - 25, 22, 70, "white")
    s.text(-20, -52, "box: both ends of the cable", "start", 13)
    s.text(L / 2, W + 34, "%d rows, %.4g apart, %.4g long, tied to the mesh; under 25 of sand" % (n, p, r))
    s.text(0, -95, "Measure: cores 1 and 2 joined at the far end; ohms at the near end / (2 x length of the reel) = ohms of one core for 1 m", "start", 13)
    s.text(0, -125, "Cut: 7.5 / (4 x ohms for 1 m) metres. With 0.085 ohm: 22.1 m", "start", 13)
    return s.out


def wiring(c, spots):
    """Step 8 and drawing PG-002: everything at 24 V, and what is plugged in on the mains side."""
    s = Sheet(0, 640, 1.0)
    out = s.out

    def block(x, y, w, h, lines, fill="white"):
        s.rect(x, y, w, h, fill)
        for i, t in enumerate(lines):
            s.text(x + w / 2, y + h - 18 - 15 * i, t, size=12)

    def wire(pts, colour, width=2.2):
        out.append('<path d="M%s" fill="none" stroke="%s" stroke-width="%s"/>' % (" L".join("%.1f,%.1f" % s.at(*p) for p in pts), colour, width))
    s.rect(12, 44, 392, 540, "rgb(244,244,240)", "#666", "7 4")
    s.text(24, 562, "DRY PLACE, 230 V side: bought and closed", "start", 13)
    s.text(430, 562, "BENCH, 24 V only", "start", 13)
    block(24, 270, 74, 60, ["socket", "behind", "30 mA"], GREEN)
    block(116, 270, 62, 60, ["six-way", "lead"], GREEN)
    wire([(98, 300), (116, 300)], "#444", 4)
    names = [(460, "timer A", "adapter A", RED), (290, "timer B", "adapter B", RED), (110, "thermostat", "adapter H", RED)]
    for y, t, a, col in names:
        block(196, y - 24, 78, 48, [t, "" if t != "thermostat" else "probe in sand"], GREEN)
        block(290, y - 24, 72, 48, [a, "24 V 5 A"], GREEN)
        wire([(178, 300), (187, 300), (187, y), (196, y)], "#444", 3)
        wire([(274, y), (290, y)], "#444", 3)
    s.rect(376, 84, 18, 402, BLUE)
    s.text(385, 494, "box 2", size=12)

    def dot(x, y):
        a, b = s.at(x, y)
        out.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#333"/>' % (a, b))
    s.rect(500, 230, 150, 300, BLUE)
    s.text(575, 512, "box 1, on the lamp", size=12)
    s.text(575, 240, "4 levers, 5-way", size=12)
    lever = {"A+": 480, "A-": 440, "B+": 310, "B-": 270}
    for y, tag, _, _ in names[:2]:
        L = "A" if y == 460 else "B"
        for sign, dy, col in (("+", 12, RED), ("-", -12, "#1b4fa0")):
            wire([(362, y + dy), (480, y + dy), (510, lever[L + sign]), (540, lever[L + sign])], col)
            dot(385, y + dy)
        s.text(440, y + 18, "+ brown", size=11)
        s.text(440, y - 28, "- blue", size=11)
    for t, y in lever.items():
        s.rect(540, y - 9, 70, 18, "white")
        s.text(575, y - 4, t, size=12)
    for k in range(1, 7):
        y = 535 - (k - 1) * 56
        L = "A" if k % 2 else "B"
        s.rect(740, y - 13, 190, 26, "rgb(255,244,190)")
        s.text(835, y - 5, "bar %d, half %s, 34 W" % (k, L), size=12)
        shift = k * 7
        for sign, dy, col in (("+", 6, RED), ("-", -6, "#1b4fa0")):
            wire([(610, lever[L + sign] + (k - 3.5) * 2), (660 + shift + (4 if sign == "+" else 0), lever[L + sign] + (k - 3.5) * 2), (660 + shift + (4 if sign == "+" else 0), y + dy), (740, y + dy)], col, 1.5)
    # tray
    s.rect(500, 60, 150, 140, BLUE)
    s.text(575, 184, "box 3, on the tray", size=12)
    s.rect(740, 60, 190, 130, "rgb(250,246,225)")
    s.text(835, 172, "heating cable in the sand", size=12)
    ys = [152, 128, 104, 80]
    near, far = 690, 716
    for i, y in enumerate(ys):
        out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#7a4a10" stroke-width="2"/>' % (*s.at(650, y), *s.at(925, y)))
        s.text(905, y + 3, "core %d" % (i + 1), size=11)
    for i, y in enumerate(ys):
        dot(640, y)
    s.text(640, 158, "", size=11)
    wire([(362, 122), (480, 122), (500, 152), (640, 152)], RED)
    wire([(362, 98), (480, 98), (500, 80), (640, 80)], "#1b4fa0")
    dot(385, 122)
    dot(385, 98)
    s.text(440, 128, "+ brown", size=11)
    s.text(440, 82, "- blue", size=11)
    for (a, b, side) in ((0, 1, "far"), (1, 2, "near"), (2, 3, "far")):
        x = 925 if side == "far" else 640
        bend = 942 if side == "far" else 622
        wire([(x, ys[a]), (bend, ys[a]), (bend, ys[b]), (x, ys[b])], "#7a4a10")
    s.text(835, 46, "far end: 1 to 2, 3 to 4. Near end: 2 to 3", size=12)
    s.text(575, 46, "both ends of the cable come back", size=12)
    s.text(575, 32, "to this box: 5 levers, 2-way", size=12)
    return out


PLANS = {"cut": cut_plan, "holes": hole_plan, "bar": bar_plan, "cable": cable_plan, "wiring": wiring}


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
    for n, (title, old, new, mode) in enumerate(STEPS, 1):
        shapes = []
        for p in res["parts"]:
            fresh = any(p["id"].startswith(k) for k in new)
            if fresh or any(p["id"].startswith(k) for k in old):
                grey = p["material"] in ("AC-BP-PB",)
                q = {"id": p["id"], "verts": [list(a) for a in p["vertices"]], "faces": p["faces"], "alpha": 1, "colour": (255, 238, 150) if p["id"].startswith("strip") else (150, 200, 130) if p["id"].startswith("seed") else ORANGE if fresh else GREY if grey else WOOD}
                if mode == "over":                                  # lamp lying on its top
                    q["verts"] = [[a, 780 - b, 2000 - h] for a, b, h in q["verts"]]
                shapes.append(q)
        shapes = arrange(shapes) if shapes else []
        W, H, mid = {4: 960, 7: 900, 8: 960}.get(n, 920), 640, 450
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Arial, sans-serif">' % (W, H, W, H),
               "<title>Step %d: %s</title>" % (n, title), '<rect width="%d" height="%d" fill="white"/>' % (W, H)]
        if shapes:
            pts = [flat(p) for s in shapes for p in s["verts"]]
            wide = max(p[0] for p in pts) - min(p[0] for p in pts)
            tall = max(p[1] for p in pts) - min(p[1] for p in pts)
            scale = min(1.1, 790 / wide, 510 / tall)
            ox = mid - scale * (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            oy = 325 - scale * (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2

            def at(p):
                q = flat(p)
                return ox + scale * q[0], oy + scale * q[1]
            for s in shapes:
                for normal, _, q in s["planes"]:
                    if -normal[0] - normal[1] + normal[2] > 0.01:
                        light = 0.72 + 0.28 * max(0, normal[2]) + 0.1 * max(0, -normal[1])
                        rgb = "rgb(%d,%d,%d)" % tuple(min(255, int(k * light)) for k in s["colour"])
                        out.append('<polygon points="%s" fill="%s" fill-opacity="%s" stroke="#333" stroke-width="0.9" stroke-linejoin="round"/>' % (
                            " ".join("%.1f,%.1f" % at(p) for p in q), rgb, s["alpha"]))
        if mode in PLANS:
            out += PLANS[mode](c, spots)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], {1: "Dimensions in mm.", 2: "Holes and slots in red, mm.", 4: "Dimensions in mm.", 5: "The lamp lies on its top.", 7: "Dimensions in mm.", 8: "Not to scale."}.get(n, "New parts in orange.")))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
        if mode == "wiring":
            with open(os.path.join(pack, "design", "drawings", "PG-002-wiring.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(out + ["</svg>"]).replace("Step 8: Wire the tray and the adapters", "PG-002 Wiring") + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
