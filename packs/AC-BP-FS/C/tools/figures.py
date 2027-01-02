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

BASE = ["horse-", "base-low", "rail-"]
BED = BASE + ["base-up", "stop-"]
TRAY = ["runner-", "tray"]
SLED = ["sled-bottom", "sled-side", "sled-block"]
STRIPS = ["strip-", "wedge-"]
# title, parts in place, new parts, mode, seen from behind
STEPS = [
    ("Measure your router and cut the parts", [], [], "parts", False),
    ("Make the base", [], BASE, "", False),
    ("Glue in the upper sheet", BASE, ["base-up"], "", False),
    ("Drill for the bolts and the pin", BASE + ["base-up"], ["stop-"], "holes", False),
    ("Make the tray", BED, TRAY, "", False),
    ("Build the sled", [], SLED, "", False),
    ("Fit the cleats and the pin", BED + SLED, ["sled-cleat", "pin"], "", False),
    ("Set up and true the rails", ["horse-", "base-low", "base-up"], ["rail-"], "strings", False),
    ("Fit the board", BED + TRAY, STRIPS + ["work"], "", False),
    ("Set the cutter and take the first pass", BED + TRAY + STRIPS + SLED + ["work", "sled-cleat", "pin"], ["router-"], "", False),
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
    wide = c["router_base"] + c["router_play"] + 2 * c["ply"]
    rows = [("P01 rail", 2, c["rail_length"], 95, 45), ("P05 sawhorse cleat", 4, 200, 95, 45), ("P06 sled bottom, 12, with slot", 1, c["sled_length"], wide, 12), ("P07 sled side", 2, c["sled_length"], 50, 18), ("P08 tray runner", 6, 590, 45, 18), ("P09 sled stop block", 2, wide - 36, 50, 18),
            ("P10 side strip", 2, 1400, 30, 12), ("P11 end strip", 2, 450, 30, 12), ("P12 wedge", 8, 250, 30, 12), ("P13 sled cleat", 2, wide, 95, 45)]
    shapes, labels, y = [], [], 0
    for name, n, length, w, thick in rows[::-1]:
        shapes.append(solid(name, 0, y, 0, [length, w, thick], ORANGE))
        labels.append(([-60, y + w / 2, 0], "%s, %.4g long: %d" % (name, length, n), "end"))
        y += w + 110
    y = 0
    for name, n, length, w, t in (("P04 tray top, 12", 1, c["sheet"], c["tray_width"], 12), ("P03 upper base sheet, 18", 1, c["sheet"], c["upper_width"], 18), ("P02 lower base sheet, 18", 1, c["sheet"], 690, 18)):
        shapes.append(solid(name, 2150, y, 0, [length, w, t], ORANGE))
        labels.append(([2150 + length / 2, y + w / 2, t], "%s: %d" % (name, n), "middle"))
        y += w + 110
    return shapes, labels


def section(p, res, ox, oy, scale):
    """Step 10: a cut across the bed, y to the right and z up, and below it the way of the cutter from above."""
    c, out = p["controlled"], []
    wood, new, steel, soft = "rgb(222,198,160)", "rgb(240,140,40)", "rgb(90,90,90)", "rgb(205,228,236)"
    top, bed, tray, deck, ty, wy = (res[k] for k in ("TOP", "BED", "TT", "DECK", "TY", "WY"))

    def rect(a, b, w, h, fill):
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333" stroke-width="0.8"/>' % (ox + scale * a, oy - scale * (b + h), scale * w, scale * h, fill))

    def text(a, b, t, anchor="middle", size=13):
        out.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s">%s</text>' % (ox + scale * a, oy - scale * b, size, anchor, t))

    def lead(a, b, a2, b2, t, anchor="middle"):
        out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#333" stroke-width="0.8"/>' % (ox + scale * a, oy - scale * b, ox + scale * a2, oy - scale * b2))
        text(a, b + (12 if b > b2 else -26), t, anchor)
    outer, ax = res["OUTER"], res["AXIS"]
    rect(0, 0, outer, c["ply"], wood)
    rect(ax - c["upper_width"] / 2, c["ply"], c["upper_width"], c["ply"], wood)
    for y in (0, outer - c["rail_t"]):
        rect(y, c["ply"], c["rail_t"], c["rail_h"], wood)
    rect(ty, bed, c["tray_width"], c["ply"], wood)
    rect(ty, bed + c["ply"], c["tray_width"], c["thin"], wood)
    rect(ty, tray, c["strip"], c["thin"], wood)
    rect(ty + c["tray_width"] - c["strip"], tray, c["strip"], c["thin"], wood)
    rect(ty + c["tray_width"] - c["strip"] - c["wedge"], tray, c["wedge"], c["thin"], soft)
    cy, low, r = ax - 40, tray + 25, c["cutter"] / 2
    rect(wy, tray, cy + r - wy, 25, new)
    rect(cy + r, tray, wy + c["work_width"] - cy - r, 28, new)
    a, hs = ax - c["sled_length"] / 2, (c["travel"] + c["slot"]) / 2
    rect(a, top, ax - hs - a, c["thin"], wood)
    rect(ax + hs, top, ax - hs - a, c["thin"], wood)
    for y in (ax - res["HALF"] - c["ply"], ax + res["HALF"]):
        rect(y, deck, c["ply"], c["side_h"], wood)
    for y in (-c["play"] - c["rail_t"], outer + c["play"]):
        rect(y, top - c["rail_h"], c["rail_t"], c["rail_h"], wood)
    rect(30 - c["pin_l"], top - c["pin_down"] - 5, c["pin_l"], 10, steel)
    rect(cy - 6, low + 12, 12, deck - low, steel)
    rect(cy - r, low, 2 * r, 12, steel)
    rect(cy - c["router_base"] / 2, deck, c["router_base"], 12, soft)
    rect(cy - 52, deck + 12, 104, 190, soft)
    text(cy, deck + 100, "router")
    lead(-130, 250, -20, top - c["pin_down"], "pin")
    lead(720, 290, ax + res["HALF"] + 9, deck + 50, "stop block")
    lead(860, 225, ax + 392, deck + 6, "sled")
    lead(150, -60, wy + 60, tray + 12, "board")
    lead(330, -60, 330, bed + 24, "tray")
    lead(560, -60, wy + c["work_width"] + 15, tray + 6, "wedges")
    text(ax, -125, "Section. The near side, where you stand, is on the left")
    # plan of the cutter's way: the near side is below
    k, px, py = 0.27, ox - 20, oy + 330

    def pr(x, y, w, h, fill, line="#333"):
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="0.8"/>' % (px + k * x, py - k * (y + h), k * w, k * h, fill, line))
    pr(0, 0, 1400, 500, "rgb(240,170,90)")
    pr(900, 0, 500, 500, "rgb(250,225,190)")
    pr(880, 250 - 40, 20, 290, "rgb(240,170,90)")
    pr(880, 0, 20, 235, "rgb(250,225,190)")
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgb(90,90,90)"/>' % (px + k * 895, py - k * 235, k * 32))
    arrow = 'stroke="rgb(200,30,30)" stroke-width="3" fill="none"'

    def tip(x, y, dx, dy):
        out.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="rgb(200,30,30)"/>' % (x + 9 * dx, y + 9 * dy, x - 6 * dy, y + 6 * dx, x + 6 * dy, y - 6 * dx))
    ax1, ay1 = px + k * 960, py - k * 60
    out.append('<path d="M%.1f,%.1f V%.1f" %s/>' % (ax1, ay1, py - k * 420, arrow))
    tip(ax1, py - k * 420, 0, -1)
    out.append('<path d="M%.1f,%.1f H%.1f" %s/>' % (px + k * 860, py + 16, px + k * 620, arrow))
    tip(px + k * 620, py + 16, -1, 0)

    def pt(x, y, t, anchor="middle"):
        out.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="%s">%s</text>' % (x, y, anchor, t))
    pt(px + k * 430, py - k * 240, "not cut yet: on the left")
    pt(px + k * 1200, py - k * 240, "cut")
    pt(ax1 + 8, py - k * 90, "push", "start")
    pt(px + k * 580, py + 21, "sled goes 20 to the left each time", "end")
    pt(px + k * 1080, py + 21, "you stand here")
    pt(px + k * 700, py - k * 500 - 10, "Seen from above: way of the cutter, which turns clockwise")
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
                glass = p["id"].startswith("router")
                shapes.append({"id": p["id"], "verts": moved(p, back, c["rail_length"], 690), "faces": p["faces"], "alpha": 0.8 if glass else 1,
                               "colour": CLEAR if glass else ORANGE if fresh else STONE if p["id"].startswith(("stop-", "pin")) else WOOD})
        spots = res["let"]
        for s in shapes:                                            # only what stands out of the wood
            if s["id"].startswith("stop-"):
                s["verts"] = [[a, b, max(h, spots["TOP"])] for a, b, h in s["verts"]]
            if s["id"] == "pin":
                s["verts"] = [[a, min(b, -c["play"] - c["rail_t"]), h] for a, b, h in s["verts"]]
        if any(s["id"] == "sled-bottom" for s in shapes):
            long = c["travel"] + c["slot"]
            shapes.append(solid("slot", spots["MID"] - c["slot"] / 2, spots["AXIS"] - long / 2, spots["DECK"], [c["slot"], long, 0.5], (70, 70, 70)))
        shapes = arrange(shapes)
        pts = [flat(p) for s in shapes for p in s["verts"]]
        wide = max(p[0] for p in pts) - min(p[0] for p in pts)
        tall = max(p[1] for p in pts) - min(p[1] for p in pts)
        scale = min(0.6, 790 / wide, 510 / tall)
        W, H, mid = {1: 1200, 10: 1420}.get(n, 900), 640, {1: 720}.get(n, 450)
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
        if mode == "holes":
            for i in range(c["pin_count"]):
                x, y = at([c["pin_first"] + i * c["pitch"], 0, spots["TOP"] - c["pin_down"]])
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="2" ry="2.6" fill="#222"/>' % (x, y))
        if mode == "strings":
            far, z = spots["OUTER"], spots["TOP"] + 1
            for a, b in (([0, 22, z], [c["rail_length"], far - 22, z]), ([0, far - 22, z], [c["rail_length"], 22, z])):
                out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="rgb(200,30,30)" stroke-width="2"/>' % (*at(a), *at(b)))
            out.append('<text x="450" y="596" font-size="14" text-anchor="middle">Red: the two strings from corner to corner</text>')
        if n == 10:
            out += section(plain, spots, 985, 250, 0.42)
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">Step %d: %s</text>' % (n, title))
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. New parts in orange.%s DRAFT: not released for construction.</text>' % (
            H - 14, man["id"], man["revision"], " Seen from behind." if back else ""))
        with open(os.path.join(folder, "step-%d.svg" % n), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    print("wrote %d step drawings" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
