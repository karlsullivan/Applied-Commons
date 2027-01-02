# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

One isometric view a step, the same viewpoint throughout. New parts are orange.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

LOW = ["long-%s%d" % (s, k) for s in "fb" for k in range(1, 5)] + ["corner-", "mid-"]
TOP = ["long-f5", "long-b5"]
BOX = LOW + TOP + ["short-", "beam-"]
OPEN = ["long-b", "corner-lb", "corner-rb", "mid-b", "short-", "beam-"]
STEPS = [
    ("Cut the parts", [], [], "parts"),
    ("Build the long walls", [], LOW, "walls"),
    ("Join the walls and set the beam", LOW, TOP + ["short-", "beam-"], ""),
    ("Fix bearers, mesh and air holes", OPEN, ["bearer-"], ""),
    ("Dig the hole and set the box", BOX + ["bearer-"], [], "hole"),
    ("Insulate and fill back", BOX + ["bearer-"], ["xwall-"], "ground"),
    ("Build the lids", BOX + ["xwall-"], ["deck-", "lbat-", "xlid-", "xlow-"], "ground"),
    ("Fit out and close", BOX + ["bearer-", "xwall-"], ["slat-", "crate-"], "ground"),
]
ORANGE, WOOD, CLEAR, BED, SOIL = (240, 140, 40), (222, 198, 160), (205, 228, 236), (190, 190, 180), (150, 125, 100)
C30, S30 = math.cos(math.pi / 6), 0.5


def moved(part, mode):
    dy = dz = 0
    if part["id"].startswith(("deck", "lbat", "xlid", "xlow")):
        dz = 420
    if mode == "walls":
        dy = 250 if part["vertices"][0][1] > 400 else -250
    return [[a, b + dy, h + dz] for a, b, h in part["vertices"]]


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
            raise SystemExit("figures: no drawing order for %s" % [shapes[i]["id"] for i in left])
        order += sorted(free)
        left -= set(free)
    return [shapes[i] for i in order]


def solid(ident, x, y, z, size, colour, alpha=1):
    v = [[a, b, c] for c in (z, z + size[2]) for b in (y, y + size[1]) for a in (x, x + size[0])]
    return {"id": ident, "verts": v, "faces": [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], "colour": colour, "alpha": alpha}


def cut_parts(c):
    """Step 1: one piece of every kind, lying flat, and its label."""
    long_, bh, t, b, x = c["in_length"] + 2 * c["board_t"], c["board_h"], c["board_t"], c["batten"], c["xps_t"]
    rows = [("P01 long board", 10, long_, bh, t), ("P02 short board", 10, c["in_width"], bh, t), ("P03 corner post", 4, c["corner_post"], b, b), ("P04 middle post", 2, c["mid_post"], bh, t),
            ("P05 beam board", 2, c["in_width"], bh, t), ("P06 bearer", 4, c["in_width"], b, b), ("P07 slat", 8, c["slat_length"], bh, t), ("P08 lid board", 14, c["lid_board"], bh, t),
            ("P09 lid batten", 6, c["lid_batten"], b, b), ("P12 stake", 4, c["stake_length"], c["stake_width"], t)]
    shapes, labels, y = [], [], 0
    for name, n, length, wide, thick in rows[::-1]:
        shapes.append(solid(name, 0, y, 0, [length, wide, thick], ORANGE))
        labels.append(([-70, y + wide / 2, 0], "%s, %.4g long: %d" % (name, length, n), "end"))
        y += wide + 85
    y = 0
    for name, n, length, wide in (("P11b lid", 2, 790, 585), ("P10c short wall", 2, 886, 585), ("P10a long wall", 2, 1185, 585)):
        shapes.append(solid(name, 1700, y, 0, [length, wide, x], ORANGE))
        labels.append(([1700 + length / 2, y + wide / 2, x], "%s, %d x %d: %d" % (name, length, wide, n), "middle"))
        y += wide + 85
    return shapes, labels


def screws(n, c):
    """Screw heads that can be seen from the front left, on the outer faces."""
    b, t, h, wide = c["batten"], c["board_t"], c["board_h"], c["in_width"] + 2 * c["board_t"]
    foot, posts = -(c["courses"] - c["courses_above"]) * h, (t + b / 2, c["in_length"] / 2 + t, c["in_length"] + t - b / 2)
    if n == 2:
        return [[x, -250, foot + k * h + z] for x in posts for k in range(c["courses"] - c["courses_above"]) for z in (40, 105)]
    if n == 3:
        return [[0, y, foot + k * h + z] for y in (t + b / 2, wide - t - b / 2) for k in range(c["courses"] - c["courses_above"]) for z in (25, 85)] + [[x, 0, z] for x in (t / 2, posts[1] - 14, posts[1] + 14, c["in_length"] + 1.5 * t) for z in (30, 115)]
    return []


def section(c, th, ox, oy, scale):
    """Step 6: a cut across the finished store in winter. y to the right, z up, the ground at 0."""
    t, b, h, x = c["board_t"], c["batten"], c["board_h"], c["xps_t"]
    wide, foot, rim = c["in_width"] + 2 * t, -(c["courses"] - c["courses_above"]) * h, c["courses_above"] * h
    lid = c["lid_boards"] * h
    out = []

    def poly(points, fill):
        out.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.9"/>' % (" ".join("%.1f,%.1f" % (ox + scale * p, oy - scale * q) for p, q in points), fill))

    def rect(y0, z0, w, hh, fill):
        poly([(y0, z0), (y0 + w, z0), (y0 + w, z0 + hh), (y0, z0 + hh)], fill)
    wood, foam, soil, stone = "rgb(222,198,160)", "rgb(240,140,40)", "rgb(170,146,120)", "rgb(200,200,195)"
    r, ct = th["cover_reach"], th["cover_t"]
    left, right = -r - 250, wide + r + 250
    poly([(left, 0), (-1000, 0), (-x, rim - 70), (-x, foot - 50), (wide + x, foot - 50), (wide + x, rim - 70), (wide + 1000, 0), (right, 0), (right, foot - 250), (left, foot - 250)], soil)
    rect(-x, foot - 50, wide + 2 * x, 50, stone)
    poly([(wide / 2 - lid / 2 - r, 0), (wide / 2 - lid / 2 - r + 120, ct), (wide / 2 - lid / 2 - 200, ct + 40), (wide / 2 - lid / 2, rim + t + ct), (wide / 2 + lid / 2, rim + t + ct),
          (wide / 2 + lid / 2 + 200, ct + 40), (wide / 2 + lid / 2 + r - 120, ct), (wide / 2 + lid / 2 + r, 0), (wide + 1000, 0), (wide + x, rim - 70), (wide + x, rim), (wide / 2 + lid / 2, rim), (wide / 2 + lid / 2, rim + t),
          (wide / 2 - lid / 2, rim + t), (wide / 2 - lid / 2, rim), (-x, rim), (-x, rim - 70), (-1000, 0)], "rgb(225,205,120)")
    for y0 in (-x, wide):
        rect(y0, foot, x, rim - foot, foam)
    for y0 in (0, wide - t):
        for k in range(c["courses"]):
            rect(y0, foot + k * h, t, h, wood)
    rect(t, foot, c["in_width"], b, wood)
    gap = (c["in_width"] - 4 * h) / 5
    for k in range(4):
        rect(t + gap + k * (h + gap), foot + b, h, t, wood)
    for k in range(2):
        for m in range(2):
            rect(t + 10 + k * (c["crate_width"] + 10), foot + b + t + m * c["crate_height"], c["crate_width"], c["crate_height"], "rgb(205,228,236)")
    rect(wide / 2 - c["lid_batten"] / 2, rim - b - x, c["lid_batten"], b + x, foam)
    rect(wide / 2 - lid / 2, rim, lid, t, wood)

    def note(at, to, text, anchor="start"):
        p, q = (ox + scale * at[0], oy - scale * at[1]), (ox + scale * to[0], oy - scale * to[1])
        out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#333" stroke-width="0.8"/><text x="%.1f" y="%.1f" font-size="14" text-anchor="%s">%s</text>' % (*p, *q, *p, anchor, text))
    note((wide / 2 + 300, 800), (wide / 2 + 250, rim + t + 150), "dry leaves or straw, %d, under a tarpaulin" % ct, "middle")
    note((-900, 620), (30, rim + 12), "lid, 100 of insulation below it", "middle")
    note((-500, foot - 330), (-x / 2, foot + 100), "insulation, 50", "end")
    note((wide / 2, foot - 330), (wide / 2, foot - 25), "gravel, mesh above it", "middle")
    note((wide + 420, foot - 330), (wide - 200, -250), "crates, two and two")
    out.append('<text x="%.1f" y="%.1f" font-size="14" text-anchor="middle">Section through the finished store in winter</text>' % (ox + scale * wide / 2, oy - scale * (foot - 450)))
    return out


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
    c = {k: v["value"] for k, v in params["controlled"].items()}
    parts = res["parts"]
    lx, ly = c["in_length"] + 2 * c["board_t"], c["in_width"] + 2 * c["board_t"]
    foot = -(c["courses"] - c["courses_above"]) * c["board_h"]
    folder = os.path.join(pack, "construction", "figures")
    os.makedirs(folder, exist_ok=True)
    for n, (title, old, new, mode) in enumerate(STEPS, 1):
        shapes, labels = cut_parts(c) if mode == "parts" else ([], [])
        if mode in ("hole", "ground"):
            # the ground is cut away in front and on the left; the back and the right stay
            gap, deep = (112, 132) if mode == "hole" else (c["xps_t"] + 2, c["xps_t"] + 2)
            low = foot - 50
            shapes += [solid("soil-0", -gap, -deep, low - 100, [lx + 2 * gap + 200, ly + 2 * deep + 200, 100], SOIL),
                       solid("soil-b", -gap, ly + deep, low, [lx + 2 * gap + 200, 200, -low], SOIL), solid("soil-r", lx + gap, -deep, low, [200, ly + 2 * deep, -low], SOIL),
                       solid("gravel", -gap + 2, -deep + 2, low, [lx + 2 * gap - 4, ly + 2 * deep - 4, 50], ORANGE if mode == "hole" else BED)]
        for p in parts:
            fresh = any(p["id"].startswith(k) for k in new)
            if fresh or any(p["id"].startswith(k) for k in old):
                sheet = False
                shapes.append({"id": p["id"], "verts": moved(p, mode), "faces": p["faces"], "colour": ORANGE if fresh else CLEAR if p["id"].startswith("x") else WOOD, "alpha": 0.45 if sheet else 1})
        shapes = arrange(shapes)
        pts = [flat(p) for s in shapes for p in s["verts"]]
        scale = {"parts": 0.22, "walls": 0.25, "hole": 0.27, "ground": 0.235}.get(mode, 0.3)
        W, H, mid = {1: 1100, 6: 1500}.get(n, 900), 640, {1: 610, 6: 345}.get(n, 450)
        ox = mid - scale * (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
        oy = 325 - scale * (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2

        def at(p):
            q = flat(p)
            return ox + scale * q[0], oy + scale * q[1]
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Arial, sans-serif">' % (W, H, W, H),
               "<title>Step %d: %s</title>" % (n, title), '<rect width="%d" height="%d" fill="white"/>' % (W, H)]
        for s in shapes:
            for normal, _, q in s["planes"]:
                if -normal[0] - normal[1] + normal[2] > 0.01:
                    light = 0.72 + 0.28 * max(0, normal[2]) + 0.1 * max(0, -normal[1])
                    rgb = "rgb(%d,%d,%d)" % tuple(min(255, int(k * light)) for k in s["colour"])
                    out.append('<polygon points="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="0.9" stroke-linejoin="round"/>' % (
                        " ".join("%.1f,%.1f" % at(p) for p in q), rgb, s["alpha"], rgb if s["colour"] in (BED, SOIL) else "#333"))
        dots = screws(n, c)
        out += ['<circle cx="%.1f" cy="%.1f" r="3" fill="#111" stroke="white" stroke-width="0.8"/>' % at(p) for p in dots]
        out += ['<text x="%.1f" y="%.1f" font-size="14" text-anchor="%s">%s</text>' % (*at(p), anchor, text) for p, text, anchor in labels]
        if n == 6:
            out += section(c, {k: v["value"] for k, v in params["thermal"].items()}, 1010, 330, 0.2)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. New parts in orange.%s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], " Dots: screws seen from this side." if dots else ""))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
