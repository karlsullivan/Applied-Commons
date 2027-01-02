#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures from the model.

    python3 tools/figures.py [PACK_DIR]

Writes construction/figures/step-1.svg ... step-5.svg: each step's parts drawn with tools/model.py
(the pack model tool) at the scale of the whole vise, so the figures follow design/parameters.json
and design/model.json. Python 3.8+ standard library only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402  (tools/model.py)

# step: (caption, part ids shown, points shown)
STEPS = [
    ("glue and screw the laminae into the two chops",
     ["rear-jaw", "rear-back", "front-jaw", "front-outer"], []),
    ("glue and screw the rear chop to the base from below",
     ["base", "rear-jaw", "rear-back"], ["jaw-top"]),
    ("lock each rod to its anchor plate between two nuts and seat it in the rear chop",
     ["base", "rear-jaw", "rear-back", "plate", "rod", "nut-inner", "nut-outer"], ["rod-axis"]),
    ("fit the front chop, washers, handwheels and acorn nuts",
     ["base", "rear-jaw", "rear-back", "plate", "rod", "nut-inner", "nut-outer", "front-jaw", "front-outer",
      "washer", "wheel-nut", "wheel", "acorn"], ["stop"]),
    ("bolt the vise to the bench top, its base flush with the bench's front edge",
     None, ["bolt", "edge-load"]),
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
        sub = dict(res)
        sub["parts"] = [p for p in res["parts"] if ids is None or p["id"] in ids
                        or (p["id"].endswith("-m") and p["id"][:-2] in ids)]
        sub["points"] = {k: v for k, v in res["points"].items() if k in points}
        sub["warnings"] = []
        svg = model.drawing_svg(sub, pid, rev, title)
        svg = svg.replace("%s revision %s: general arrangement, drawing %s-001" % (pid, rev, code),
                          "%s revision %s: construction step %d of %d: %s" % (pid, rev, i, len(STEPS), caption))
        svg = svg.replace("%s revision %s: general arrangement</title>" % (pid, rev),
                          "%s revision %s: construction step %d</title>" % (pid, rev, i))
        path = os.path.join(out_dir, "step-%d.svg" % i)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote %s (%d parts)" % (os.path.relpath(path, pack), len(sub["parts"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
