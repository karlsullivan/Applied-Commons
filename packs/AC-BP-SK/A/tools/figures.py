# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

One isometric view a step, from the front left or, where it says so, from behind. New parts are orange.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

GROUND = ["block-", "flag-", "rod-", "beam-"]
FRAME = GROUND + ["joist-", "cleat-"]
WALLS = ["plate-", "stud-", "post-", "header-"]
FLOOR = ["xfloor", "deck-", "jamb-"]
LINED = ["xwall-", "line-"]
OUT = ["block-", "beam-", "joist-", "clad-", "plate-", "stud-", "post-", "header-", "jamb-", "deck-", "xfloor", "rafter-", "close-"]
ROOF = ["glaze-", "strip-", "cap"]
# title, parts in place, new parts, mode, seen from behind
STEPS = [
    ("Cut the parts", [], [], "parts", False),
    ("Set the blocks, beams and anchors", [], GROUND, "", False),
    ("Lay the joists", GROUND, ["joist-", "cleat-"], "", False),
    ("Raise the wall frames", ["block-", "beam-", "joist-"], WALLS, "", False),
    ("Lay the floor", ["block-", "beam-", "joist-"] + WALLS, FLOOR, "", True),
    ("Set the rafters", ["block-", "beam-", "joist-"] + WALLS + FLOOR, ["rafter-"], "", False),
    ("Insulate and line", ["block-", "beam-", "joist-"] + WALLS + FLOOR + ["rafter-"], LINED, "", True),
    ("Clad the walls", ["block-", "beam-", "joist-"] + WALLS + FLOOR + ["rafter-"] + LINED, ["clad-", "close-"], "", False),
    ("Hang the baffle and fans", OUT + LINED, ["batten-f", "baffle-", "fan-"], "", True),
    ("Lay the clear roof", OUT, ROOF, "", False),
    ("Hang the doors", OUT + ROOF, ["dskin-", "dfr-", "dout-"], "", True),
    ("Wire the fans and load", OUT + LINED + ROOF + ["batten-f", "baffle-", "fan-"], ["bearer-", "stack", "cover"], "", True),
]
ORANGE, WOOD, CLEAR, STONE = (240, 140, 40), (222, 198, 160), (205, 228, 236), (185, 185, 180)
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
    """Step 1: one piece of every kind, lying flat, and its label."""
    b, h = c["stud"], c["deep"]
    rows = [("P01 floor beam", 2, c["beam_length"], h, b), ("P02 joist", 7, c["width"], h, b), ("P03 anchor cleat", 4, 250, h, b), ("P04 rafter", 6, c["rafter_length"], h, b), ("P05 header board", 2, c["length"], h, b), ("P06 back post", 2, 1589, h, b),
            ("P07 front plate", 2, c["length"], b, b), ("P08 front stud", 6, 579, b, b), ("P09 side plate", 2, 1400, b, b), ("P10 side studs", 4, 1240, b, b), ("P11 jamb", 2, 1521, b, b), ("P12 baffle batten", 1, 2444, b, b), ("P13 door stile", 4, c["door_height"], b, b), ("P14 door rail", 6, 1158, b, b), ("P15 stack bearer", 7, c["stack_width"], b, b)]
    shapes, labels, y = [], [], 0
    for name, n, length, wide, thick in rows[::-1]:
        shapes.append(solid(name, 0, y, 0, [length, wide, thick], ORANGE))
        labels.append(([-70, y + wide / 2, 0], "%s, %s%.4g long: %d" % (name, "932 and " if "side studs" in name else "", length, n), "end"))
        y += wide + 205
    y = 0
    for name, n, length, wide, t in (("S5 baffle, 18", 2, 1222, 646, 18), ("S4 deck, 18", 2, 1495, 1250, 18), ("S1 door sheet, 8", 4, 1630, 1248, 8)):
        shapes.append(solid(name, 3500, y, 0, [length, wide, t], ORANGE))
        labels.append(([3500 + length / 2, y + wide / 2, t], "%s: %d" % (name, n), "middle"))
        y += wide + 120
    return shapes, labels


def section(p, res, ox, oy, scale):
    """Step 12: a cut across the loaded kiln. y to the right, z up."""
    c = p["controlled"]
    out, slope, seat = [], math.tan(math.radians(c["pitch"])), c["rafter_seat"]
    under = c["plate_top"] - slope * seat
    W, floor = c["width"], c["xps_t"] + c["deck_t"]
    foot = -2 * c["deep"]
    ground = foot - c["block_h"] + c["sunk"]

    def poly(points, fill):
        out.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.8"/>' % (" ".join("%.1f,%.1f" % (ox + scale * a, oy - scale * b) for a, b in points), fill))

    def rect(y0, z0, w, h, fill):
        poly([(y0, z0), (y0 + w, z0), (y0 + w, z0 + h), (y0, z0 + h)], fill)

    def roof(low, high, y0, y1, fill):
        """A band of the roof between two depths measured upright from the rafters' lower edge."""
        poly([(y0, under + slope * y0 + low), (y1, under + slope * y1 + low), (y1, under + slope * y1 + high), (y0, under + slope * y0 + high)], fill)
    wood, foam, soil, clear, new = "rgb(222,198,160)", "rgb(205,228,236)", "rgb(170,146,120)", "rgb(170,215,240)", "rgb(240,140,40)"
    rect(-250, ground - 330, W + 500, 330, soil)
    for y in (c["beam_y1"], c["beam_y2"]):
        rect(y + 22.5 - 95, foot - c["block_h"], 190, c["block_h"], "rgb(200,200,195)")
        rect(y, foot, c["stud"], c["deep"], wood)
    rect(0, -c["deep"], W, c["deep"], wood)
    rect(c["stud"], 0, W - c["stud"], c["xps_t"], foam)
    rect(c["stud"], c["xps_t"], W - c["stud"], c["deck_t"], wood)
    rect(0, 0, c["stud"], c["plate_top"], wood)
    rect(c["stud"], floor, c["xps_t"], c["plate_top"] - floor, foam)
    rect(-c["clad_t"], -30, c["clad_t"], c["plate_top"] + 60, wood)
    rect(c["width"] - 90, res["HEAD"] - c["deep"], 45, c["deep"], wood)
    rect(c["width"] - 45, res["HEAD"] - c["deep"], 45, c["deep"], wood)
    rect(W, -20, 61, c["door_height"], foam)
    up = c["deep"] / math.cos(math.radians(c["pitch"]))
    roof(0, up, 0, W + 60, wood)
    roof(up, up + 14, -45, W + 60, clear)
    rect(c["stack_y"], floor, c["stack_width"], c["stud"], wood)
    for k in range(c["layers"]):
        z = floor + c["stud"] + k * (c["board_thick"] + c["sticker"])
        rect(c["stack_y"], z, c["stack_width"], c["board_thick"], new)
    y, z = res["BAFFLE"], res["BLOW"]
    rect(c["stack_y"], z - 37, c["stack_width"], 8, wood)
    rect(y, z, c["deck_t"], under + slope * y - z, wood)
    rect(y + c["deck_t"], res["FANZ"] - 60, c["fan_deep"], 120, "rgb(90,90,90)")

    def line(points, text="", at=None, anchor="middle"):
        q = ["%.1f,%.1f" % (ox + scale * a, oy - scale * b) for a, b in points]
        (x1, y1), (x2, y2) = [(ox + scale * a, oy - scale * b) for a, b in points[-2:]]
        n = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        out.append('<polyline points="%s" fill="none" stroke="rgb(200,30,30)" stroke-width="2.4"/><polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="rgb(200,30,30)"/>' % (
            " ".join(q), x2 + 7 * ux, y2 + 7 * uy, x2 - 5 * uy, y2 + 5 * ux, x2 + 5 * uy, y2 - 5 * ux))
    line([(230, 250), (230, 700), (480, 890)])
    line([(560, 920), (1130, res["FANZ"])])
    line([(1300, res["FANZ"]), (1400, res["FANZ"] - 60), (1400, 500)])
    line([(1390, 420), (1280, 400)])
    line([(320, 400), (250, 400)])

    def note(a, b, text, anchor="start"):
        out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#333" stroke-width="0.8"/><text x="%.1f" y="%.1f" font-size="14" text-anchor="%s">%s</text>' % (ox + scale * a[0], oy - scale * a[1], ox + scale * b[0], oy - scale * b[1], ox + scale * a[0], oy - scale * a[1] - 3, anchor, text))
    note((200, 1500), (500, under + slope * 500 + up + 10), "clear roof, south", "middle")
    note((900, 1880), (y + 10, z + 560), "baffle with six fans", "middle")
    note((W + 130, 1100), (W + 40, 1000), "door")
    out.append('<text x="%.1f" y="%.1f" font-size="14" text-anchor="middle">Section: red arrows show the air</text>' % (ox + scale * W / 2, oy - scale * (ground - 430)))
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
    plain = {g: {k: v["value"] for k, v in params[g].items()} for g in ("controlled",)}
    c, parts = plain["controlled"], res["parts"]
    folder = os.path.join(pack, "construction", "figures")
    os.makedirs(folder, exist_ok=True)
    for n, (title, old, new, mode, back) in enumerate(STEPS, 1):
        shapes, labels = cut_parts(c) if mode == "parts" else ([], [])
        for p in parts:
            fresh = any(p["id"].startswith(k) for k in new)
            if fresh or any(p["id"].startswith(k) for k in old):
                glass = p["id"].startswith("glaze")
                shapes.append({"id": p["id"], "verts": moved(p, back, c["length"], c["width"]), "faces": p["faces"], "alpha": 0.6 if glass else 1,
                               "colour": ORANGE if fresh and not glass else CLEAR if p["id"].startswith(("x", "glaze")) else STONE if p["id"].startswith(("block", "flag", "rod", "fan")) else WOOD})
        spots = res["let"]
        shapes = arrange(shapes)
        pts = [flat(p) for s in shapes for p in s["verts"]]
        wide = max(p[0] for p in pts) - min(p[0] for p in pts)
        tall = max(p[1] for p in pts) - min(p[1] for p in pts)
        scale = min(0.27, 790 / wide, 540 / tall)
        W, H, mid = {1: 1200, 12: 1420}.get(n, 900), 640, {1: 700}.get(n, 450)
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
                        " ".join("%.1f,%.1f" % at(p) for p in q), rgb, s["alpha"], "#333"))
        out += ['<text x="%.1f" y="%.1f" font-size="14" text-anchor="%s">%s</text>' % (*at(p), anchor, text) for p, text, anchor in labels]
        if n == 12:
            out += section(plain, spots, 960, 465, 0.215)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. New parts in orange.%s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], " Seen from behind." if back else ""))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
