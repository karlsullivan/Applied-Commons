# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Steps 1 to 3 are flat drawings of the cutting; the others are isometric views of one mould. New parts are orange.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

BASE = ["base", "bearer-", "cleat-"]
WALLS = ["wall-", "cross-", "wedge-", "packing"]
CAST = ["slab-", "test-bar"]
# title, parts in place, new parts, flat drawing
STEPS = [
    ("Saw the sheet", [], [], "sheet"),
    ("Cut battens and wedges", [], [], "wedge"),
    ("Cut the housings", [], [], "housing"),
    ("Seal the edges and build the base", [], BASE, ""),
    ("Fit walls and wedges", BASE, WALLS, ""),
    ("Cast the first slabs", BASE + WALLS, CAST, ""),
    ("Take them out", BASE + CAST, WALLS, ""),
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


def sheet_plan(c, spots):
    """Step 1: the sheet, 2500 across the page."""
    s = Sheet(70, 520, 0.31)
    L, W, h, k = spots["L"], spots["W"], c["slab_t"], 4
    pale, blue = "rgb(248,225,190)", "rgb(205,228,236)"
    s.rect(0, 0, 2500, 1250, "white")
    for i in range(4):
        s.rect(i * (W + k), 1250 - L, W, L, pale)
        s.text(i * (W + k) + W / 2, 1250 - L / 2 - 20, "A")
    s.text(W / 2, 1250 - L + 40, "%.4g x %.4g" % (W, L), size=11)
    left = 4 * (W + k)
    for i in range(4):
        x = left + i * (h + k)
        s.rect(x, 1250 - 412, h, 412, blue)
        s.rect(x, 1250 - 2 * 412 - k, h, 412, blue)
    s.text(2510, 1250 - 206, "C, 8 pieces", "start")
    for i in range(5):
        y = i * (h + k)
        if i < 4:
            for q in range(2):
                s.rect(q * (L - 10 + k), y, L - 10, h, "rgb(214,232,205)")
            s.rect(2 * (L - 10 + k), y, 412, h, blue)
        else:
            for q in range(6):
                s.rect(q * (412 + k), y, 412, h, blue)
    s.text(-12, 2 * (h + k), "B", "end")
    s.text(-12, 4 * (h + k) + 8, "C", "end")
    s.text(2510, 100, "8 B and 10 C", "start")
    s.line(0, 1250 - L - 10, 2500, 1250 - L - 10, "#c81e1e", 1.8)
    s.text(2510, 1250 - L - 20, "first cut", "start")
    s.text(1250, 1275, "sheet 2500 x 1250, cuts of 4; strips %.4g wide; rest white" % h, size=13)
    return s.out


def wedge_plan(c, spots):
    """Step 2: one block and the pair it gives, seen from above, and the battens."""
    s = Sheet(120, 330, 2.0)
    L, b, a, z = c["wedge_l"], c["batten"], c["wedge_thick"], c["wedge_thin"]

    def shape(points, fill):
        s.out.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="1"/>' % (" ".join("%.1f,%.1f" % s.at(*p) for p in points), fill))
    s.rect(0, 0, L, b, "white")
    shape([(0, 0), (L, 0), (L, z), (0, a)], "rgb(248,225,190)")
    shape([(0, b), (L, b), (L, b - a), (0, b - z)], "rgb(240,170,90)")
    s.text(L / 2, b + 9, "block %.4g x %.4g x %.4g, from above" % (L, b, b))
    s.text(-5, a / 2 - 3, "%.4g" % a, "end")
    s.text(-5, b - z / 2 - 3, "%.4g" % z, "end")
    s.text(L + 5, z / 2 - 3, "%.4g" % z, "start")
    s.text(L + 5, b - a / 2 - 3, "%.4g" % a, "start")
    s.text(L / 2, -14, "two slanting cuts: two wedges F, white is waste")
    o = 230
    drive = (a + z - c["gap"]) / ((a - z) / L)
    f = c["gap"]
    shape([(o, 0), (o + L, 0), (o + L, z), (o, a)], "rgb(248,225,190)")
    shape([(o + drive, f - z), (o + L + drive, f - a), (o + L + drive, f), (o + drive, f)], "rgb(240,170,90)")
    s.line(o - 15, 0, o + L + 65, 0)
    s.line(o - 15, f, o + L + 65, f)
    s.text(o + L / 2 + 25, f + 9, "the pair in its gap of %.4g: about %.0f out of line" % (f, drive))
    s.text(o + L / 2 + 25, -14, "tap both towards each other")
    y = -75
    for name, n, length in (("D cleat", 8, spots["L"]), ("E bearer", 12, spots["W"]), ("G packing strip, %.4g thick" % c["pack"], 4, spots["L"] - 2 * c["side"])):
        s.rect(0, y, length / 5, 9, "rgb(248,225,190)")
        s.text(length / 5 + 5, y + 1, "%s, %.4g long: %d (smaller scale)" % (name, length, n), "start")
        y -= 20
    return s.out


def housing_plan(c, spots):
    """Step 3: a long wall seen from above, and the same with its measures from one end."""
    s = Sheet(60, 300, 0.92)
    ln, t, h = spots["L"] - 2 * c["side"], c["ply"], c["housing"]
    at = [c["stub"], spots["X1"] + c["slab"] - c["side"], spots["X2"] + c["slab"] - c["side"], spots["X3"] + c["bar_w"] - c["side"]]
    s.rect(0, 0, ln, t, "rgb(248,225,190)")
    for x in at:
        s.rect(x, t - h, t, h, "white", "#c81e1e")
        s.line(x, t, x, t + 45, "#c81e1e", 0.8)
    for x, dy in zip(at, (50, 50, 50, 78)):
        s.text(x, t + dy, "%.4g" % x)
    s.line(at[3], t + 45, at[3], t + 72, "#c81e1e", 0.8)
    s.text(ln / 2, -40, "long wall B from above, %.4g long; the housings face the concrete" % ln)
    s.text(ln / 2, 140, "near side of each housing, from the left end")
    z = Sheet(330, 520, 6)
    z.rect(0, 0, 40, t, "rgb(248,225,190)")
    z.rect(11, t - h, 18.3, h + 1, "white", "white")
    z.rect(11, t - h, 18.3, 0.01, "none", "#c81e1e")
    z.line(11, t - h, 11, t, "#c81e1e", 1.4)
    z.line(29.3, t - h, 29.3, t, "#c81e1e", 1.4)
    z.text(20, t + 2, "18.3 wide")
    z.text(42, t - h / 2 - 1, "%.4g deep" % h, "start")
    z.text(42, 4, "%.4g left" % (t - h), "start")
    return s.out + z.out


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
                grey = p["material"] == "concrete"
                q = {"id": p["id"], "verts": [list(a) for a in p["vertices"]], "faces": p["faces"], "alpha": 1, "colour": ORANGE if fresh else GREY if grey else WOOD}
                if n == 7:                                          # drawn off, in the order they come
                    move = {"wedge": (0, 150, 0), "packing": (0, -230, 0), "wall-1": (0, -140, 0), "wall-2": (0, 230, 0), "cross-1": (-260, 0, 0), "slab-1": (-130, 0, 0), "slab-2": (90, 0, 0),
                            "cross-3": (170, 0, 0), "test-bar": (240, 0, 0), "cross-4": (330, 0, 0)}
                    dx, dy, dz = next((m for k, m in move.items() if p["id"].startswith(k)), (0, 0, 0))
                    q["verts"] = [[a + dx, b + dy, h + dz] for a, b, h in q["verts"]]
                shapes.append(q)
        shapes = arrange(shapes) if shapes else []
        W, H, mid = {1: 980, 2: 1010, 3: 1000}.get(n, 900), 640, 450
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
        if mode:
            out += {"sheet": sheet_plan, "wedge": wedge_plan, "housing": housing_plan}[mode](c, spots)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], {1: "One sheet, four moulds.", 2: "Dimensions in mm.", 3: "Cuts in red, mm."}.get(n, "New parts in orange." if n < 7 else "Wedges and walls in orange, as they come off.")))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
