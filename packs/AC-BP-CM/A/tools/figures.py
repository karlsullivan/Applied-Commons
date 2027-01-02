# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

One isometric view a step, from the saw's side or, where it says so, from the tip's side. New parts are orange.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

FRAME = ["rail-", "end-near", "end-far", "bolt-"]
YOKES = ["yoke-", "pad-", "plug-"]
RODS = ["rod-"]
GRIP = ["post-", "grip"]
HOOD = ["arm-", "hood-"]
LADDER = ["ladder-", "rung-"]
BEARERS = ["bearer-", "chock-", "end-block-"]
MILL = FRAME + YOKES + RODS + GRIP + HOOD
# title, parts in place, new parts, mode, seen from the tip's side
STEPS = [
    ("Measure your saw and cut the steel", [], [], "parts", False),
    ("Drill", [], [], "drill", False),
    ("Bolt the frame", [], FRAME, "", False),
    ("Make the yokes", [], YOKES, "", False),
    ("Hang the yokes on the rods", FRAME, YOKES + RODS, "", False),
    ("Fit the grip", FRAME + YOKES + RODS, GRIP, "", False),
    ("Build the hood over the tip", FRAME + YOKES + RODS + GRIP, HOOD, "", True),
    ("Clamp the bar", MILL, ["saw-"], "", False),
    ("Make ladder, bearers and chocks", [], LADDER + BEARERS, "", False),
    ("Set up the log and make the first cut", MILL + LADDER + BEARERS + ["saw-"], ["log"], "", False),
]
ORANGE, WOOD, CLEAR, STEEL = (240, 140, 40), (222, 198, 160), (205, 228, 236), (175, 182, 190)
C30, S30 = math.cos(math.pi / 6), 0.5


def moved(part, back, lx, ly):
    return [[lx - a, ly - b, h] if back else [a, b, h] for a, b, h in part["vertices"]]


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


def solid(ident, x, y, z, size, colour, alpha=1):
    v = [[a, b, c] for c in (z, z + size[2]) for b in (y, y + size[1]) for a in (x, x + size[0])]
    return {"id": ident, "verts": v, "faces": [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], "colour": colour, "alpha": alpha}


def cut_parts(c):
    """Step 1: the steel, lying flat, and its label."""
    rows = [("P01 cross rail", 2, c["rail_len"], 50, 30), ("P02 end piece", 2, c["end_len"], 50, 30), ("P03 yoke", 4, c["yoke"], 30, 30), ("P04 grip post", 2, 230, 30, 30), ("P05 grip", 1, 380, 30, 30),
            ("P06 rod M12", 4, c["rod_len"], 12, 12), ("P07 pad, flat 40 x 8", 4, 30, 40, 8), ("P08 hood arm, flat 40 x 8", 2, 160, 40, 8)]
    shapes, labels, y = [], [], 0
    for name, n, length, w, thick in rows[::-1]:
        for k in range(n):
            shapes.append(solid(name + str(k), 0, y, 0, [length, w, thick], ORANGE))
            if not k:
                labels.append(([-25, y + w / 2, 0], "%s, %.4g long: %d" % (name, length, n), "end"))
            y += w + 14
        y += 26
    return shapes, labels


class Sheet:
    """Flat drawing: millimetres to the page, y up."""

    def __init__(self, ox, oy, scale):
        self.ox, self.oy, self.k, self.out = ox, oy, scale, []

    def at(self, a, b):
        return self.ox + self.k * a, self.oy - self.k * b

    def rect(self, a, b, w, h, fill="none", line="#333", dash=""):
        x, y = self.at(a, b + h)
        self.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="0.9"%s/>' % (x, y, self.k * w, self.k * h, fill, line, ' stroke-dasharray="%s"' % dash if dash else ""))

    def hole(self, a, b, d):
        self.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="white" stroke="#c81e1e" stroke-width="1.4"/>' % (*self.at(a, b), max(1.8, self.k * d / 2)))

    def line(self, a, b, a2, b2, colour="#333", width=0.9):
        self.out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="%s"/>' % (*self.at(a, b), *self.at(a2, b2), colour, width))

    def text(self, a, b, t, anchor="middle", size=13):
        self.out.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s">%s</text>' % (*self.at(a, b), size, anchor, t))

    def tip(self, a, b, dx, dy, colour="rgb(200,30,30)"):
        x, y = self.at(a, b)
        self.out.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (x + 9 * dx, y - 9 * dy, x + 6 * dy, y + 6 * dx, x - 6 * dy, y - 6 * dx, colour))


def drill_plan(c):
    """Step 2: every steel part with its holes, measured from its left end."""
    s = Sheet(250, 78, 0.8)
    y = 0

    def part(name, length, width, holes, note):
        nonlocal y
        s.rect(0, y - width, length, width, "rgb(248,225,190)")
        for a, b, d in holes:
            s.hole(a, y - width + b, d)
        s.text(-14, y - width / 2 - 4, name, "end")
        s.text(length + 14, y - width / 2 - 4, note, "start")
        for a in sorted({h[0] for h in holes}):
            s.text(a, y - width - 15, "%.4g" % a, size=11)
        y -= width + 36
    ln, near, far = c["rail_len"], c["near"], c["far"]
    vert = [near - 14, near + 14, far - 14, far + 14]
    part("P01 rail, from above", ln, c["rail_w"], [(a, 15, 9) for a in vert], "9 in the top wall, 15 in the bottom wall under it")
    part("P01 rear rail, from the side", ln, c["rail_h"], [(a, b, 9) for a in (110, 390) for b in (14, 36)], "9 through, 14 and 36 up; rear rail only")
    e = c["end_len"]
    mid = e / 2
    part("P02 end piece, from above", e, c["end_w"], [(15, 11, 9), (15, 39, 9), (e - 15, 11, 9), (e - 15, 39, 9), (mid - c["rod_x"], 25, 13), (mid + c["rod_x"], 25, 13)], "9: 11 and 39 from an edge; 13: in the middle")
    q = c["yoke"]
    part("P03 yoke", q, c["tube"], [(q / 2 - c["rod_x"], 15, 13), (q / 2, 15, 6.5), (q / 2 + c["rod_x"], 15, 13)], "13 - 6.5 - 13, all through")
    part("P04 grip post, from the side", 230, 30, [(9, 15, 9), (31, 15, 9), (215, 15, 9)], "9 through; 9 is the lower end")
    part("P05 grip, from the side", 380, 30, [(50, 15, 9), (330, 15, 9)], "9 through")
    part("P07 pad", 40, 30, [(20, 15, 6.5)], "6.5, sunk for the screw's head")
    part("P08 hood arm", 160, 40, [(15, 20, 13), (128, 10, 5.5), (128, 30, 5.5)], "13 for the rod; 5.5 sunk from below")
    return s.out


def end_view(c, v, x0):
    """Step 10: seen from behind along the log, and from above."""
    out = []
    s = Sheet(x0 + 110, 195, 0.38)
    wood, steel, soft, new = "rgb(222,198,160)", "rgb(175,182,190)", "rgb(205,228,236)", "rgb(240,170,90)"
    r = c["log_d"] / 2
    s.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#333" stroke-width="0.9"/>' % (*s.at(v["LC"], v["TOP"] - r), s.k * r, new))
    b0 = v["LC"] - r
    s.rect(b0, v["LOW"] - 95, c["bearer"], 95, wood)
    for y in (v["LC"] - v["CH"], v["LC"] + v["CH"]):
        g = -1 if y < v["LC"] else 1
        pts = [(y, v["LOW"] + 45), (y + g * 65, v["LOW"] + 45), (y + g * 65, v["LOW"]), (y - g * 45, v["LOW"])]
        s.out.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.9"/>' % (" ".join("%.1f,%.1f" % s.at(*p) for p in pts), wood))
    for y in (v["LY"], v["LY"] + c["ladder_w"] - 45):
        s.rect(y, v["TOP"], 45, 95, wood)
    s.rect(v["LY"] + 45, v["TOP"], c["ladder_w"] - 90, 45, wood)
    s.rect(0, v["RU"], c["rail_len"], c["rail_h"], steel)
    for y in (c["near"], c["far"]):
        s.rect(y - 25, v["RU"] + c["rail_h"], 50, 30, steel)
        s.rect(y - 6, v["ROD0"], 12, c["rod_len"], "rgb(120,125,130)")
        s.rect(y - 15, v["YB"], 30, 30, steel)
        s.rect(y - 15, -v["YB"] - 30, 30, 30, steel)
    s.rect(c["hood_end"] - 45, v["HB"], 45, 95, wood)
    s.rect(c["hood_end"] - 100, v["HB"] + 95, 100, 22, wood)
    s.rect(60, v["RU"] + 205, 380, 30, steel)
    for y in (95, 375):
        s.rect(y, v["RU"] + 5, 30, 200, steel)
    s.rect(0, -4, c["bar_free"], 8, "rgb(200,30,30)", "rgb(200,30,30)")
    s.rect(-260, -c["saw_deep"], 260, c["saw_deep"] + 45, soft)
    s.text(-130, -75, "saw")
    s.text(250, v["RU"] + 262, "left hand on the grip")
    s.text(-270, 62, "right hand: throttle", "start")
    s.line(-230, 55, -230, 40)
    s.line(700, -60, 560, 0)
    s.text(705, -70, "chain", "start")
    s.line(700, 150, 650, 75)
    s.text(705, 145, "hood", "start")
    s.text(v["LC"], v["TOP"] - 250, "log")
    s.text(v["LC"], v["LOW"] - 135, "Seen from in front: the mill comes towards you")
    out += s.out
    t = Sheet(x0 + 40, 575, 0.3)                                    # x up the page, y to the left, as it is

    def across(y, w):
        return 620 - y - w
    t.rect(across(b0, 450), -90, 450, 480, "rgb(240,200,140)")
    for y in (v["LY"], v["LY"] + c["ladder_w"] - 45):
        t.rect(across(y, 45), -90, 45, 480, wood)
    t.rect(across(0, c["bar_free"]), 0, c["bar_free"], 80, "rgb(200,200,200)")
    for x in (-125, 175):
        t.rect(across(0, c["rail_len"]), x, c["rail_len"], 30, steel)
    t.rect(across(-260, 260), -90, 260, 230, soft)
    t.text(across(-130, 0), 15, "saw")
    t.line(across(265, 0), 225, across(265, 0), 340, "rgb(200,30,30)", 3)
    t.tip(across(265, 0), 340, 0, 1)
    t.line(across(500, 0), 92, across(60, 0), 92, "rgb(200,30,30)", 2.5)
    t.tip(across(60, 0), 92, 1, 0)
    t.out.append('<circle cx="%.1f" cy="%.1f" r="9" fill="rgb(200,30,30)"/>' % t.at(across(-330, 0), 0))
    t.text(across(-370, 0), -12, "you", "start")
    t.text(across(-20, 0), 330, "the mill goes this way", "start")
    t.text(across(-20, 0), 270, "the cutting edge of the chain", "start")
    t.text(across(-20, 0), 215, "runs towards the saw", "start")
    t.text(across(265, 0), -178, "Seen from above")
    return out + t.out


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
    for n, (title, old, new, mode, back) in enumerate(STEPS, 1):
        shapes, labels = cut_parts(c) if mode == "parts" else ([], [])
        for p in res["parts"]:
            fresh = any(p["id"].startswith(k) for k in new)
            if fresh or any(p["id"].startswith(k) for k in old):
                wood = p["material"].endswith("spruce") or "C24" in p["material"]
                q = {"id": p["id"], "verts": [list(a) for a in moved(p, back, 0, 0)], "faces": p["faces"], "alpha": 0.75 if p["id"] == "saw-body" else 1,
                     "colour": CLEAR if p["id"].startswith("saw-") else ORANGE if fresh else WOOD if wood else STEEL}
                if n == 4:                                          # yokes pulled apart, so that the pads show
                    far, up = "far" in p["id"], p["id"].endswith("up")
                    q["verts"] = [[a, b - (150 if far else 0), h + (60 if up else -60) + (0 if "pad" not in p["id"] else (-35 if up else 35))] for a, b, h in q["verts"]]
                if n == 9 and p["id"].startswith(("bearer", "chock")):
                    q["verts"] = [[a, b - 700, h + 380] for a, b, h in q["verts"]]
                if n == 9 and p["id"].startswith("chock"):
                    q["verts"] = [[a, b, h + 60] for a, b, h in q["verts"]]
                shapes.append(q)
        shapes = arrange(shapes) if shapes else []
        W, H, mid = {1: 900, 2: 1080, 10: 1420}.get(n, 900), 640, {1: 560}.get(n, 450)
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
            out += ['<text x="%.1f" y="%.1f" font-size="14" text-anchor="%s">%s</text>' % (*at(p), anchor, text) for p, text, anchor in labels]
        if mode == "drill":
            out += drill_plan(c)
        if n == 10:
            out += end_view(c, spots, 960)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s%s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], "Holes in red, mm from the left end." if n == 2 else "New parts in orange.", " Seen from the tip's side." if back else ""))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
