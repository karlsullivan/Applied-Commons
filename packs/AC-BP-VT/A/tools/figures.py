# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Steps 1 and 2 are flat drawings of the cutting; the others are isometric. New parts are orange.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

GRID = ["main-", "edge-", "cross-"]
STAND = ["leg-", "rail-", "panel-", "seat-"]
UNDER = ["pad-", "mount-", "motor"]
MOULD = ["mould-", "stiffener-", "clamp-", "rod-"]
# title, parts in place, new parts, flat drawing
STEPS = [
    ("Saw the sheet", [], [], "sheet"),
    ("Notch and drill the ribs", [], [], "ribs"),
    ("Glue the grid", [], GRID, ""),
    ("Drill and fit the top", [], [], "holes"),
    ("Build the stand", [], STAND, ""),
    ("Turn the table over: pads, motor, mounts", GRID + ["top"], UNDER, "over"),
    ("Set the table on its stand", STAND, GRID + ["top"] + UNDER, ""),
    ("Mould and clamps", STAND + GRID + ["top"] + UNDER, MOULD, ""),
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


def sheet_plan(c, spots):
    """Step 1: the sheet, 2500 across the page."""
    s = Sheet(40, 510, 0.36)
    k, L, W, h = 4, c["length"], c["width"], c["rib"]
    s.rect(0, 0, 2500, 1250, "white")
    s.rect(0, 0, L, W, PALE)
    s.text(L / 2, W / 2, "A  %.4g x %.4g" % (L, W))
    for i in range(6):
        ln = L - 2 * c["ply"] if i < 4 else L
        s.rect(0, W + k + i * (h + k), ln, h, BLUE if i < 4 else GREEN)
        s.text(ln / 2, W + k + i * (h + k) + 35, "B  964 x 100" if i < 4 else "C  1000 x 100", size=12)
    y, x0 = 1250, L + k
    for n, w, hh, name, fill in ((2, W, c["seat"], "F  620 x 150", PALE), (4, spots["PAD_L"], c["pad_x"], "E 253 x 150", GREEN), (2, 2 * c["edge_off"], h, "D  524 x 100", BLUE), (2, 2 * c["edge_off"], h, "D  524 x 100", BLUE),
                                 (1, L, c["panel"], "G  1000 x 360", PALE), (2, W, c["panel"], "H  620 x 360", GREEN)):
        y -= hh
        for i in range(n):
            s.rect(x0 + i * (w + k), y, w, hh, fill)
            s.text(x0 + i * (w + k) + w / 2, y + hh / 2 - 12, name, size=12)
        y -= k
    s.line(L + k / 2, -20, L + k / 2, 1270, RED, 1.8)
    s.text(L + 10, 1282, "first cut")
    s.text(1250, -60, "sheet 2500 x 1250, smooth side up; cuts of 4; white is left over")
    return s.out


def ribs_plan(c, spots):
    """Step 2: notches and holes of the ribs, from the side."""
    s = Sheet(40, 200, 0.86)
    h, t = c["rib"], c["ply"]
    ln = c["length"] - 2 * t
    s.rect(0, 0, ln, h, BLUE)
    for x in (c["cross_x"] - 2 * t, c["length"] - c["cross_x"] - t):
        s.rect(x, h / 2, t, h / 2 + 1, "white", RED)
        s.text(x + t / 2, h + 12, "%.4g" % x)
    for x in (ln / 2 - 62.5, ln / 2 + 62.5):
        s.rect(x - 7, 0, 14, h, "none", RED, "4 3")
        s.text(x, -22, "%.4g" % x)
    s.text(ln / 2, 45, "2 holes of 14", size=12)
    s.text(8, 45, "B + B, two layers, 36 thick", "start", 12)
    s.text(ln - 8, 45, "notches 18.5 wide, 50 deep", "end", 12)
    s.text(ln / 2, -45, "main rib, make two. Measures from the left end: near side of a notch, middle of a hole")
    s.oy = 440
    w = 2 * c["edge_off"]
    s.rect(0, 0, w, h, BLUE)
    off = c["edge_off"]
    for x in (off - c["rib_off"] - c["twin"] / 2, off + c["rib_off"] - c["twin"] / 2):
        s.rect(x, -1, c["twin"], h / 2 + 1, "white", RED)
        s.text(x + c["twin"] / 2, -20, "%.4g" % x)
    s.text(w / 2, 70, "D  inner cross rib, make two", size=12)
    s.text(w / 2, -45, "notches 36.5 wide, 50 deep, from below; near sides")
    z = Sheet(700, 500, 2.0)
    z.rect(0, 0, 36, 100, BLUE)
    z.line(18, 0, 18, 100, "#333", 1)
    z.rect(11, 0, 14, 100, "none", RED, "4 3")
    z.text(18, 104, "36")
    z.text(18, -10, "main rib from its end:", size=12)
    z.text(18, -18, "hole in the middle, 11 left on each side", size=12)
    return s.out + z.out


def holes_plan(c, spots):
    """Step 4: top from above; below it a pad, a seat and a clamp beam."""
    s = Sheet(50, 375, 0.5)
    L, W, cy = c["length"], c["width"], c["width"] / 2
    s.rect(0, 0, L, W, PALE)

    def ring(sh, x, y, d, dash=""):
        a, b = sh.at(x, y)
        sh.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="1.2"%s/>' % (a, b, sh.k * d / 2, RED, ' stroke-dasharray="4 3"' if dash else ""))
    for x in (L / 2 - 62.5, L / 2 + 62.5):
        for y in (cy - c["rib_off"], cy + c["rib_off"]):
            ring(s, x, y, 40)
        s.text(x, cy + 105, "%.4g" % x, size=12)
    s.text(L / 2, cy - 100, "4 holes of 40, over the holes in the main ribs, %.4g and %.4g from the edge" % (cy - c["rib_off"], cy + c["rib_off"]), size=12)
    deep = cy - c["rod_off"]
    for x in (c["clamp_x"], L - c["clamp_x"]):
        for y in (0, W):
            s.rect(x - 5.5, 0 if y == 0 else W - deep - 5.5, 11, deep + 5.5, "white", RED)
            ring(s, x, deep if y == 0 else W - deep, 32, "dash")
    s.text(0, -28, "notch 11 wide, 19.5 deep, middle %.4g from the end; ring of 32, 3 deep, in the underside" % c["clamp_x"], "start", 12)
    s.text(L / 2, W + 12, "top A from above, 1000 x 620")
    z = Sheet(610, 200, 0.6)
    pl, px = spots["PAD_L"], c["pad_x"]
    z.rect(0, 0, pl, px, GREEN)
    at = c["mount_off"] - c["rib_off"] + c["twin"] / 2
    ring(z, at, px / 2, 11)
    ring(z, at, px / 2, 32, "dash")
    z.text(pl / 2, px + 10, "pad E, make four: hole of 11", size=12)
    z.text(at, -22, "%.4g from the main rib's end" % at, size=12)
    z.text(at, -46, "ring of 32, 5 deep, on the grid's side", size=12)
    f = Sheet(610, 420, 0.5)
    f.rect(0, 0, W, c["seat"], PALE)
    for y in (cy - c["mount_off"], cy + c["mount_off"]):
        ring(f, y, c["mount_x"], 11)
        ring(f, y, c["mount_x"], 32, "dash")
        f.text(y, c["mount_x"] - 55, "%.4g" % y, size=12)
    f.text(W / 2, c["mount_x"] - 5, "%.4g from the outer edge" % c["mount_x"], size=12)
    f.text(W / 2, c["seat"] + 12, "seat F, make two: 2 holes of 11", size=12)
    f.text(W / 2, -30, "outer edge below; ring of 32, 5 deep, in the underside", size=12)
    q = Sheet(50, 530, 0.8)
    q.rect(0, 0, W, c["clamp_w"], BLUE)
    for a in (0, W - deep - 5.5):
        q.rect(a, c["clamp_w"] / 2 - 5.5, deep + 5.5, 11, "white", RED)
    q.text(W / 2, 12, "clamp beam L from above, 620 x 35, 45 high: slots 11 wide, 19.5 deep", size=12)
    return s.out + z.out + f.out + q.out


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
                grey = p["material"] in ("bought", "steel 8.8", "rubber, steel plates")
                q = {"id": p["id"], "verts": [list(a) for a in p["vertices"]], "faces": p["faces"], "alpha": 1, "colour": ORANGE if fresh else GREY if grey else WOOD}
                if mode == "over":                                  # table lying on its top
                    q["verts"] = [[a, c["width"] - b, spots["Z_TOP"] - h] for a, b, h in q["verts"]]
                shapes.append(q)
        shapes = arrange(shapes) if shapes else []
        W, H, mid = {1: 980, 2: 960, 4: 970}.get(n, 900), 640, 450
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
        if mode in ("sheet", "ribs", "holes"):
            out += {"sheet": sheet_plan, "ribs": ribs_plan, "holes": holes_plan}[mode](c, spots)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], {1: "Dimensions in mm.", 2: "Cuts in red, mm.", 4: "Cuts in red, mm.", 6: "The table lies on its top."}.get(n, "New parts in orange.")))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
