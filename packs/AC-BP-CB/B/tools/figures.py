#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures from the model.

    python3 tools/figures.py [PACK_DIR]

Writes the model views in construction/figures. Each step's parts drawn with tools/model.py
(the pack model tool) at the scale of the whole set, so the figures follow design/parameters.json
and design/model.json. Python 3.8+ standard library only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402  (tools/model.py)

# step: (caption, part ids shown, points shown)
def wall(k, sides):
    return ["wall-%d-%d" % (k, j) for j in range(1, 7)] + ["%s-%d%s" % (n, k, x) for x in sides for n in ("front-stop", "rear-stop", "back-batten")]


FRAME = wall(1, "r") + wall(2, "lr") + wall(3, "lr") + wall(4, "l")
STEPS = [
    ("the four walls: end walls with battens inside, dividers with battens on both sides", FRAME, []),
    ("back boards and the two front rails tie the walls",
     FRAME + ["back-%d" % j for j in range(1, 7)] + ["rail-top", "rail-bottom"], []),
    ("front boards dropped into the channels", None, []),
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
        number, name = [(4, 'step-4'), (5, 'step-5'), (6, 'step-6')][i-1]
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


if __name__ == "__main__":
    sys.exit(main(sys.argv))
