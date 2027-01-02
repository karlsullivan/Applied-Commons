#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures from the model.

    python3 tools/figures.py [PACK_DIR]

Writes the model views in construction/figures. Each step's parts drawn with tools/model.py
(the pack model tool) at the scale of the whole cabinet, so the figures follow design/parameters.json
and design/model.json. Also writes design/drawings/TC-002-section.svg, the true section
through the cleats. Python 3.8+ standard library only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402  (tools/model.py)

# step: (caption, part ids shown, points shown)
STEPS = [
    ("glue and bolt the cabinet cleat to the back",
     ["back", "cab-cleat", "cab-cleat-bevel", "bolt-1", "bolt-2", "bolt-3", "bolt-4"], []),
    ("glue the carcass; the screws hold it while the glue sets",
     ["back", "cab-cleat", "cab-cleat-bevel", "side-l", "side-r", "top", "bottom", "shelf"], []),
    ("fix the wall cleat and the lower batten to the studs",
     ["wall-cleat", "wall-cleat-bevel", "batten"], ["wall-screw-top", "wall-screw-bottom", "batten-screw"]),
    ("lower the empty cabinet until the bevels seat, then drive the retaining screws",
     ["wall-cleat", "wall-cleat-bevel", "batten", "back", "cab-cleat", "cab-cleat-bevel", "side-l", "side-r", "top",
      "bottom", "shelf"], ["bevel-mid", "retaining-screw"]),
    ("hang the doors", None, []),
]


def plain(node):
    """The values of a parameters file, without their units and sources."""
    if isinstance(node, dict):
        return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
    return node


def section(params):
    """TC-002: the true section through a stud, with the bevel as it is cut (the model tool draws boxes only)."""
    c, w, h = params["controlled"], params["wall"], params["hardware"]
    t, H, g, f = c["panel"], c["height"], w["lining_max"], c["tip_flat"]
    zc = H - c["cabinet_cleat_height"]            # heights from the cabinet's underside
    zw = zc + t - c["wall_cleat_height"]
    s, ox, oz = 0.6, 95, 262                      # 1 mm on the sheet = 1 / 0.6 mm
    X = lambda y: ox + s * y                      # noqa: E731
    Z = lambda z: oz - s * z                      # noqa: E731
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm" '
           'font-family="sans-serif" font-size="3.6">',
           "<title>AC-BP-TC revision C: section through a stud, drawing TC-002</title>",
           '<rect x="5" y="5" width="410" height="287" fill="white" stroke="black" stroke-width="0.5"/>']

    def poly(pts, fill):
        out.append('<polygon points="%s" fill="%s" stroke="black" stroke-width="0.3"/>'
                   % (" ".join("%.2f,%.2f" % (X(y), Z(z)) for y, z in pts), fill))

    def box(y0, y1, z0, z1, fill):
        poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], fill)

    def screw(y_head, z, length, d, dk):
        poly([(y_head, z - dk / 2), (y_head, z + dk / 2), (y_head - dk / 2, z + d / 2), (y_head - length + d, z + d / 2),
              (y_head - length, z), (y_head - length + d, z - d / 2), (y_head - dk / 2, z - d / 2)], "#444")

    def note(y, z, tz, text):
        out.append('<path d="M%.2f %.2f L236 %.2f" stroke="#b00" stroke-width="0.2" fill="none"/>' % (X(y), Z(z), tz - 1.2))
        out.append('<text x="238" y="%.2f">%s</text>' % (tz, text))

    box(-g - w["stud_depth_min"], -g, -20, H + 20, "#f3e3c3")
    box(-g, 0, -20, H + 20, "#dddddd")
    box(0, t, 0, c["batten_height"], "#e8c98f")
    poly([(0, zw), (t, zw), (t, zc + t - f), (t - f, zc + t - f), (0, zc)], "#e8c98f")
    poly([(0, H), (t, H), (t, zc + t), (f, zc + f), (0, zc + f)], "#c9dcef")
    box(t, 2 * t, 0, H, "#c9dcef")
    for z in (0, c["shelf_bottom_up"], H - t):
        box(2 * t, 2 * t + c["carcass_depth"], z, z + t, "#c9dcef")
    box(2 * t + c["carcass_depth"], 3 * t + c["carcass_depth"], -c["door_lip"], H, "#c9dcef")
    d, dk = h["screw_d"], h["screw_head"]
    for i in (1, 2, 3, 4):
        screw(t, zw + c["wall_screw_row_%d" % i], h["screw_length"], d, dk)
    screw(t, c["batten_screw_up"], h["screw_length"], d, dk)
    screw(2 * t, c["retaining_screw_up"], h["retaining_length"], d, dk)
    zb, cb = zc + c["bolt_up_cleat"], c["bolt_counterbore_depth"]
    box(0, cb, zb - 9, zb + 9, "white")
    box(cb - 3.5, cb, zb - 8, zb + 8, "#444")
    box(cb, cb + h["bolt_length"], zb - 3, zb + 3, "#444")
    box(2 * t, 2 * t + h["washer_t"], zb - 9, zb + 9, "#444")
    box(2 * t + h["washer_t"], 2 * t + h["washer_t"] + h["nut_h"], zb - 5, zb + 5, "#444")
    rows = ", ".join("%g" % c["wall_screw_row_%d" % i] for i in (1, 2, 3, 4))
    note(cb + h["bolt_length"], zb, 40, "carriage bolt M6 x 50, washer 18, lock nut; head %g deep in the cleat" % cb)
    note(t / 2, zc + t / 2, 62, "bevel: one flat plane at 45 degrees, %g out and %g up;" % (t, t))
    out.append('<text x="238" y="67">both sharp tips planed %g flat</text>' % f)
    note(t, zw + c["wall_screw_row_4"], 96, "wall cleat %g: four 6 x 80 at each stud," % c["wall_cleat_height"])
    out.append('<text x="238" y="101">%s above its lower edge</text>' % rows)
    note(2 * t, c["retaining_screw_up"], 205, "retaining screw 6 x 100, %g up" % c["retaining_screw_up"])
    note(t, c["batten_screw_up"], 236, "batten %g: one 6 x 80 at each stud, %g up" % (c["batten_height"], c["batten_screw_up"]))
    out.append('<text x="46" y="16">stud, %g or more</text>' % w["stud_depth_min"])
    out.append('<text x="89" y="16">lining, 0 to %g</text>' % g)
    out.append('<text x="20" y="282" font-size="4.4" font-weight="bold">AC-BP-TC revision C, TC-002: section through a stud</text>')
    out.append('<text x="20" y="288">Drawn from design/parameters.json by tools/figures.py. Millimetres. Hinges, eyes and padlock not drawn. '
               "DRAFT: not released for construction.</text>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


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
        number, name = [(3, 'step-3'), (4, 'step-4'), (7, 'step-7'), (9, 'step-9'), (11, 'step-11')][i-1]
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
    path = os.path.join(pack, "design", "drawings", "TC-002-section.svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(section(plain(params)))
    print("wrote %s" % os.path.relpath(path, pack))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
