# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

One isometric view a step, the same viewpoint and scale throughout. New parts are orange. The wedges are
not in the model (it knows boxes only); they are worked out here from the same parameters.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

BOX = ["front-1", "back-1", "side-1", "fpost-1", "bpost-1"]
WALLS = ["front-1", "back-1", "fpost-1", "bpost-1"]
STEPS = [
    ("Cut the parts", [], [], "parts"),
    ("Build the front and back walls", [], WALLS, "walls"),
    ("Join the walls with the side boards", WALLS, ["side-1"], ""),
    ("Fix the wedges", BOX, ["batten-1", "wedge-1"], ""),
    ("Make the lid frame", BOX + ["batten-1", "wedge-1"], ["rail-1", "cross-1"], "lift"),
    ("Fix the sheet", BOX + ["batten-1", "wedge-1", "rail-1", "cross-1"], ["sheet-1"], "lift"),
    ("Hang the lid", BOX + ["batten-1", "wedge-1"], ["rail-1", "cross-1", "sheet-1"], ""),
    ("Set the frames in place", ["front-", "back-", "side-", "wedge-", "rail-", "cross-", "sheet-"], ["bar-"], "bed"),
]
ORANGE, WOOD, CLEAR, BED, SOIL = (240, 140, 40), (222, 198, 160), (205, 228, 236), (190, 190, 180), (150, 125, 100)
NOTCHES = (140, 230, 320)  # from the prop's screw
C30, S30 = math.cos(math.pi / 6), 0.5


def wedges(c):
    out = []
    lo, hi = c["front_boards"] * c["board_h"], c["back_boards"] * c["board_h"]
    y0, y1, t = c["board_t"], c["box_depth"] - c["board_t"], c["board_t"]
    for f in (1, 2):
        off = (f - 1) * (c["box_length"] + c["batten"])
        for s, x in (("l", off), ("r", off + c["box_length"] - t)):
            v = [[x, y0, lo], [x + t, y0, lo], [x, y1, lo], [x + t, y1, lo], [x, y1, hi], [x + t, y1, hi]]
            out.append({"id": "wedge-%d%s" % (f, s), "vertices": v, "faces": [[0, 1, 3, 2], [2, 3, 5, 4], [0, 4, 5, 1], [0, 2, 4], [1, 5, 3]]})
    return out


def moved(part, mode):
    dy = dz = 0
    if mode == "lift" and part["id"].startswith(("rail", "cross", "sheet")):
        dz = 330
    if mode == "walls":
        dy = 150 if part["id"].startswith(("back", "bpost")) else -150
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
    side, bh, t, b = c["box_depth"] - 2 * c["board_t"], c["board_h"], c["board_t"], c["batten"]
    cross = (c["lid_width"] - 3 * b) / 2
    rows = [("P01 front board", 2, c["box_length"], bh, t), ("P02 back board", 3, c["box_length"], bh, t), ("P03 side board", 4, side, bh, t), ("P04 wedge", 2, side, bh, t),
            ("P05 front post", 2, c["front_post"], b, b), ("P06 back post", 2, c["back_post"], b, b), ("P07 side batten", 2, c["side_batten"], b, b),
            ("P08 lid rail", 3, c["rail_length"], b, b), ("P09 lid cross piece", 4, cross, b, b), ("P13 prop", 1, 400, b, t)]
    shapes, labels, y = [], [], 0
    for name, n, length, wide, thick in rows[::-1]:
        s = solid(name, 0, y, 0, [length, wide, thick], ORANGE)
        if name.startswith("P04"):
            s["verts"] = [[x, yy, z] for z in (0, thick) for x, yy in ((0, y), (length, y), (0, y + wide))]
            s["faces"] = [[0, 2, 1], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [0, 3, 5, 2]]
        shapes.append(s)
        labels.append(([-70, y + wide / 2, 0], "%s, %.4g long: %d" % (name, length, n), "end"))
        y += wide + 85
    shapes.append(solid("P10", 1300, 700, 0, [c["lid_width"], c["sheet_length"], c["sheet_t"]], ORANGE, 0.45))
    labels.append(([1300 + c["lid_width"] / 2, 700 + c["sheet_length"] / 2, 10], "P10 sheet, %d x %d: 1" % (c["lid_width"], c["sheet_length"]), "middle"))
    return shapes, labels


def screws(n, c):
    """Screw heads that can be seen from the front left, on the outer faces."""
    b, t, h, d = c["batten"], c["board_t"], c["board_h"], c["box_depth"]
    if n == 2:
        return [[x, -150, k * h + z] for x in (t + b / 2, c["box_length"] - t - b / 2) for k in range(c["front_boards"]) for z in (40, 105)]
    if n == 3:
        return [[0, y, k * h + z] for y in (t + b / 2, d - t - b / 2) for k in range(c["front_boards"]) for z in (25, 85)]
    if n == 4:
        top = c["front_boards"] * h
        return [[0, d / 2, k * h + z] for k in range(c["front_boards"]) for z in (40, 105)] + [[0, d / 2, top + 30], [0, d - t - b / 2, top + 40], [0, d - t - b / 2, top + 95]]
    return []


def lid_open(c, ox, oy, scale):
    """Step 7: the open lid from the side, worked out from the sizes. Returns SVG and the opening at each notch."""
    fr, bk, b, t, d = c["front_boards"] * c["board_h"], c["back_boards"] * c["board_h"], c["batten"], c["board_t"], c["box_depth"]
    tilt = math.atan2(bk - fr, d - 2 * t)
    hz = fr + (d - t) * math.tan(tilt)
    seat = (t / 2, fr)

    def on_lid(along, up, turn):
        a = tilt - turn
        return (d - along * math.cos(a) + up * -math.sin(a), hz - along * math.sin(a) + up * math.cos(a))
    opening = []
    turns = []
    for notch in NOTCHES:
        lo, hi = 0.0, 1.5
        for _ in range(50):
            m = (lo + hi) / 2
            p = on_lid(c["rail_length"] - 150, b / 2, m)
            lo, hi = (m, hi) if math.hypot(p[0] - seat[0], p[1] - seat[1]) < notch else (lo, m)
        turns.append(lo)
        front, shut = on_lid(c["rail_length"], 0, lo), on_lid(c["rail_length"], 0, 0)
        opening.append(front[1] - shut[1])
    turn = turns[1]

    def px(p):
        return "%.1f,%.1f" % (ox + scale * p[0], oy - scale * p[1])

    def poly(points, fill, extra=""):
        return '<polygon points="%s" fill="%s" stroke="#333" stroke-width="1"%s/>' % (" ".join(px(p) for p in points), fill, extra)
    wood, orange, clear = "rgb(222,198,160)", "rgb(240,140,40)", "rgb(205,228,236)"
    out = [poly([(0, 0), (t, 0), (t, fr), (0, fr)], wood), poly([(d - t, 0), (d, 0), (d, bk), (d - t, bk)], wood), poly([(t, 0), (d - t, 0), (d - t, bk), (t, fr)], "rgb(240,228,208)")]
    out.append(poly([on_lid(0, 0, turn), on_lid(c["rail_length"], 0, turn), on_lid(c["rail_length"], b, turn), on_lid(0, b, turn)], wood))
    out.append(poly([on_lid(0, b, turn), on_lid(c["sheet_length"], b, turn), on_lid(c["sheet_length"], b + 10, turn), on_lid(0, b + 10, turn)], clear))
    p = on_lid(c["rail_length"] - 150, b / 2, turn)
    ux, uz = (seat[0] - p[0]) / NOTCHES[1], (seat[1] - p[1]) / NOTCHES[1]
    nx, nz = (-uz, ux) if -uz * 1 > 0 else (uz, -ux)

    def bar(along, across):
        return (p[0] + ux * along + nx * across, p[1] + uz * along + nz * across)
    # the edge with the notches faces the wall: the wall top reaches 15 into it
    edge, far = 15, 15 - b
    line = [bar(-20, far), bar(380, far), bar(380, edge)]
    for notch in NOTCHES[::-1]:
        line += [bar(notch + 30, edge), bar(notch + 30, 0), bar(notch, 0), bar(notch, edge)]
    out.append(poly(line + [bar(-20, edge)], orange))
    out.append('<circle cx="%s" cy="%s" r="3" fill="#111"/>' % tuple(px(p).split(",")))
    q = on_lid(420, b / 2, turn)
    w = (d - 420 * math.cos(tilt), hz - 420 * math.sin(tilt) - 25)
    m = ((q[0] + w[0]) / 2 + 60, (q[1] + w[1]) / 2 - 60)
    out.append('<path d="M%s Q%s %s" fill="none" stroke="rgb(240,140,40)" stroke-width="3"/>' % (px(q), px(m), px(w)))
    out.append('<path d="M%s L%s L%s" fill="none" stroke="rgb(240,140,40)" stroke-width="5"/>' % (px((d + 4, bk - 38)), px((d + 4, hz)), px(tuple(on_lid(-4, 36, turn)))))
    out.append('<path d="M%s L%s" fill="none" stroke="rgb(240,140,40)" stroke-width="4"/>' % (px((-6, 190)), px((-6, 100))))

    def label(at, to, text, anchor="start"):
        x, y = px(at).split(",")
        return '<path d="M%s L%s" stroke="#333" stroke-width="0.8" fill="none"/><text x="%s" y="%s" font-size="14" text-anchor="%s">%s</text>' % (px(at), px(to), x, y, anchor, text)
    out.append(label((-150, 40), (-8, 110), "hook", "end"))
    out.append(label((-150, 400), bar(270, 0), "prop, three notches", "end"))
    out.append(label((700, 120), (w[0] + 20, w[1] - 5), "cord"))
    out.append(label((970, 300), (d + 5, bk - 20), "hinge"))
    out.append('<text x="%.1f" y="%.1f" font-size="14">From the side, lid on the second notch</text>' % (ox - 60, oy + 34))
    return out, opening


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
    bed = {k: v["value"] for k, v in params["bed"].items()}
    parts = res["parts"] + wedges(c)
    folder = os.path.join(pack, "construction", "figures")
    os.makedirs(folder, exist_ok=True)
    for n, (title, old, new, mode) in enumerate(STEPS, 1):
        shapes, labels = cut_parts(c) if mode == "parts" else ([], [])
        if mode == "bed":
            x0, y0 = c["box_length"] + c["batten"] / 2 - bed["outer_length"] / 2, c["box_depth"] / 2 - c["bar_length"] / 2
            long_, wide, t, low = bed["outer_length"], c["bar_length"], 28, bed["rim"] - 290
            # the front board is drawn in lengths that end beside the bars, so that every part has one place in the order
            ends = [x0, c["box_length"], 2 * c["box_length"] + c["batten"], x0 + long_]
            shapes += [solid("bed-f%d" % k, ends[k], y0, low, [ends[k + 1] - ends[k], t, 290], BED) for k in range(3)]
            shapes += [solid("bed-b", x0, y0 + wide - t, low, [long_, t, 290], BED), solid("soil", x0 + t, y0 + t, low, [long_ - 2 * t, wide - 2 * t, 290 - bed["rim"]], SOIL)]
            shapes += [solid("bed-l", x0, y0 + t, low, [t, wide - 2 * t, 290], BED), solid("bed-r", x0 + long_ - t, y0 + t, low, [t, wide - 2 * t, 290], BED)]
        for p in parts:
            fresh = any(p["id"].startswith(k) for k in new)
            if fresh or any(p["id"].startswith(k) for k in old):
                sheet = p["id"].startswith("sheet")
                shapes.append({"id": p["id"], "verts": moved(p, mode), "faces": p["faces"], "colour": ORANGE if fresh else CLEAR if sheet else WOOD, "alpha": 0.45 if sheet else 1})
        shapes = arrange(shapes)
        pts = [flat(p) for s in shapes for p in s["verts"]]
        scale = {"parts": 0.27, "bed": 0.26}.get(mode, 0.33)
        W, H, mid = {1: 1100, 7: 1500}.get(n, 900), 640, {1: 640, 7: 400}.get(n, 450)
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
        if n == 7:
            extra, opening = lid_open(c, 930, 540, 0.44)
            out += extra
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. New parts in orange.%s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], " Dots: screws seen from this side." if dots else ""))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings; the lid's front edge rises %s mm on the three notches" % (len(STEPS), ", ".join("%.0f" % k for k in opening)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
