#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures from the model.

    python3 tools/figures.py [PACK_DIR]

Writes construction/figures/step-1.svg ... step-5.svg: each step's parts drawn with tools/model.py
(the pack model tool) at the scale of the whole sled, so the figures follow design/parameters.json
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
    ("screw the two runners to the base underside",
     ["base", "runner"], []),
    ("stand the fence on the base and fix it from below into its bottom-edge hole and slot",
     ["base", "fence", "fence-pivot-screw", "fence-adjust-screw"], ["fence-face"]),
    ("through-bolt the two guard reaction blocks to the fence",
     ["base", "fence", "guard-reaction-1", "guard-reaction-2",
      "guard-bolt-1-1", "guard-bolt-1-2", "guard-bolt-2-1", "guard-bolt-2-2"], []),
    ("fit the arm caps, hold-down studs, knobs and hold-down blocks",
     ["guard-reaction-1", "guard-reaction-2", "guard-arm-1", "guard-arm-2",
      "guard-stud-1", "guard-stud-2", "guard-knob-1", "guard-knob-2",
      "guard-block-1", "guard-block-2", "guard-screw-1-1", "guard-screw-1-2",
      "guard-screw-2-1", "guard-screw-2-2"], ["guard-stud-1"]),
    ("fit the length stop plates, then square the fence by the five-cut method",
     ["base", "fence", "stop-1", "stop-2", "stop-1-bolt", "stop-2-bolt",
      "stop-1-knob", "stop-2-knob"], ["blade-slot-start"]),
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
