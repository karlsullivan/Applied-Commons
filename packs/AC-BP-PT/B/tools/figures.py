#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures from the model.

    python3 tools/figures.py [PACK_DIR]

Writes the model views in construction/figures. Each step's parts drawn with tools/model.py
(the pack model tool) at the scale of the whole tunnel, so the figures follow design/parameters.json
and design/model.json. Python 3.8+ standard library only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402  (tools/model.py)

# step: (caption, part ids shown, points shown)
ONE = ["post-al", "post-ar", "rafter-al", "rafter-ar", "stud-front-l", "stud-front-r", "header-front"]
FRAMES = ["%s-%s%s" % (n, f, x) for f in "abcdefg" for x in "lr" for n in ("post", "rafter", "stub", "heel")]
FRAMES += ["cleat-%s%s%d" % (f, x, k) for f in "abcdefg" for x in "lr" for k in (1, 2)]
STEPS = [
    ("an end frame with door studs and header; the five inner frames have none", ONE, []),
    ("seven frames on their stubs, joined by the ridge, middle and hip boards",
     FRAMES + ["%s-%s" % (n, x) for n in ("ridge", "mid", "hip") for x in "lr"], ["ground"]),
    ("the whole frame, ready for the film", None, ["ground"]),
]


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, ".."))
    with open(os.path.join(pack, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        params = json.load(f)
    with open(os.path.join(pack, "design", "model.json"), encoding="utf-8") as f:
        mdl = json.load(f)
    res = model.resolve(params, mdl)
    if res["errors"]:
        print("model errors: %s" % res["errors"])
        return 1
    pid, rev, title = man["id"], man["revision"], man["title"]
    code = pid.split("-")[-1]
    out_dir = os.path.join(pack, "construction", "figures")
    os.makedirs(out_dir, exist_ok=True)
    for i, (caption, ids, points) in enumerate(STEPS, 1):
        number, name = [(3, 'step-3'), (5, 'step-5'), (6, 'step-6')][i-1]
        sub = dict(res)
        sub["parts"] = [p for p in res["parts"] if ids is None or p["id"] in ids
                        or (p["id"].endswith("-m") and p["id"][:-2] in ids)]
        sub["points"] = {k: v for k, v in res["points"].items() if k in points}
        sub["warnings"] = []
        svg = model.drawing_svg(sub, pid, rev, title)
        svg = svg.replace("%s revision %s: general arrangement, drawing %s-001" % (pid, rev, code),
                          "%s revision %s: assembly step %d: %s" % (pid, rev, number, caption))
        svg = svg.replace("%s revision %s: general arrangement</title>" % (pid, rev),
                          "Step %d: %s revision %s assembly view</title>" % (number, pid, rev))
        path = os.path.join(out_dir, name + ".svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote %s (%d parts)" % (os.path.relpath(path, pack), len(sub["parts"])))
    return 0


def eave_plate(root):
    """The screw pattern of an eave, from design/parameters.json."""
    import json, math, os
    p = json.load(open(os.path.join(root, "design/parameters.json"), encoding="utf-8"))
    c = {k: v["value"] for k, v in p["controlled"].items()}
    h = {k: v["value"] for k, v in p["hardware"].items()}
    half = c["td"] / 2
    q = math.radians(22.5)
    post, raft = (0.0, -1.0), (math.sqrt(0.5), math.sqrt(0.5))
    inward, along = (math.cos(q), -math.sin(q)), (math.sin(q), math.cos(q))
    ax, az = -half / math.cos(q) * inward[0], -half / math.cos(q) * inward[1]
    X = lambda y, z: "%.1f,%.1f" % (100 + (y + 60) * 1.1, 40 + (330 - z) * 1.1)
    poly = lambda pts, style: '<polygon points="%s" %s/>' % (" ".join(X(*a) for a in pts), style)
    text = lambda x, y, t, w="normal": '<text x="%d" y="%d" font-size="15" font-weight="%s">%s</text>' % (x, y, w, t)
    out = []
    ix, iz = -ax, -az
    n = 420
    out.append(poly([(ax, az), (ix, iz), (half, -n), (-half, -n)], 'fill="none" stroke="#777"'))
    r1, r2 = (ax + n * raft[0], az + n * raft[1]), (ix + n * raft[0], iz + n * raft[1])
    out.append(poly([(ax, az), (ix, iz), r2, r1], 'fill="none" stroke="#777"'))
    t = c["plate_l"] / 2 / math.cos(q)
    f = lambda u: (ax + inward[0] * c["plate_w"] + along[0] * u, az + inward[1] * c["plate_w"] + along[1] * u)
    out.append(poly([(ax, az), (ax, az - t), f(-c["plate_l"] / 2), f(c["plate_l"] / 2), (ax + t * raft[0], az + t * raft[1])], 'fill="#f1e2c4" fill-opacity="0.6" stroke="black" stroke-width="2"'))
    for d in (post, raft):
        side = (-d[1], d[0])
        for face in (0, 1):
            for k in range(h["columns"]):
                a = h["first"] + k * h["column_pitch"] + face * h["offset"]
                for s in [j - (h["rows"] - 1) / 2 for j in range(h["rows"])]:
                    x, y = X(d[0] * a + side[0] * s * h["row_pitch"], d[1] * a + side[1] * s * h["row_pitch"]).split(",")
                    out.append('<circle cx="%s" cy="%s" r="5" fill="%s" stroke="black"/>' % (x, y, "white" if face else "black"))
    x, y = X(0, 0).split(",")
    out.append('<circle cx="%s" cy="%s" r="3" fill="red"/>' % (x, y))
    first = [h["first"] + k * h["column_pitch"] for k in range(h["columns"])]
    lines = ["Eave plate and its screws, seen from the front", "Blank %d x %d x %d mm plywood, trimmed flush to the outer edges" % (c["plate_l"], c["plate_w"], c["plate_t"]),
             "Red: the joint, where the centre lines meet", "Black: screws of this face, %s mm from the joint" % ", ".join("%d" % a for a in first),
             "White: screws of the other face, %s mm" % ", ".join("%d" % (a + h["offset"]) for a in first),
             "Three rows: on the centre line and %d mm each side of it" % h["row_pitch"], "%d screws in each member on each face, 4.5 x %d" % (h["rows"] * h["columns"], h["screw45"]), "AC-BP-PT revision B. DRAFT: not released for construction."]
    for k, line in enumerate(lines):
        out.append(text(560, 560 + 26 * k, line, "bold" if k == 0 else "normal"))
    path = os.path.join(root, "construction/figures/eave-plate.svg")
    open(path, "w", encoding="utf-8", newline="\n").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1150 900" width="1150" height="900" font-family="Arial, sans-serif">\n<rect width="1150" height="900" fill="white"/>\n%s\n</svg>\n' % "\n".join(out))
    print("wrote construction/figures/eave-plate.svg")


if __name__ == "__main__":
    eave_plate(sys.argv[1] if len(sys.argv) > 1 else ".")
    sys.exit(main(sys.argv))
