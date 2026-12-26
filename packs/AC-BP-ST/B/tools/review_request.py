#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the JSON body of an independent-review request for this pack revision.

    python3 tools/review_request.py REQUESTED_BY [COMMIT] > request.json

Send it to AC's POST /packs/reviews/requests. It carries the pack's text
files (not the drawings' SVG, the STL or DXF, the offline page, or the build
and check scripts, which a reviewer does not need and which would crowd out
the rest), the drawings' dimension metadata, and a fresh check report.
"""
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.abspath(os.path.join(HERE, ".."))

FILES = [
    "manifest.json", "README.md", "design-basis.md", "design/parameters.json",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "materials/prices.csv", "materials/tools.csv", "materials/procurement.md",
    "construction/instructions.md",
    "engineering/calculations/calc.py", "engineering/calculations/results.md",
    "engineering/risk-assessment.md", "engineering/review.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md", "operation/maintenance.md",
    "economics/productive-economics.md", "sources/sources.md", "sources/selection.md",
    "design/cad/storage-rack.scad", "design/cad/cleat-wall.scad", "okh.yml", "../research/G-01-adopt-screen.md",
]
FOCUS = [
    "overturning and the wall: the empty, unanchored tipping check; the anchors only stop tipping: 2 screws 5 x 90 through the top rail into every stud of a timber-frame wall clear of the frames (studs assumed 600 mm, 45 x 95, C18; at least 2 usable studs wherever they fall), withdrawal and head pull-through per ETA-11/0030, the rail as a cantilever to the nearest usable stud",
    "racking across the depth: shallow diagonal braces (about 19 and 22 degrees) in the shelf zone only, the lower front and middle posts as columns held by them, the notional force (300 N at the top shelf plus 1/200 of the vertical load) and the sway limit",
    "racking along the rack: two back panels fastened only along their vertical edges, and whether their uplift is carried as assumed",
    "the Gridfinity shelf: lean-out on the cleat with the load on the front row (no friction taken), screws into plywood edges at half capacity, 4 x 30 screws below 6d penetration, and the 0.5 kg per grid unit duty",
    "rung-to-post joints: four 5 x 70 screws in a lapped joint, edge and end distances, and the post eccentricity from the lapped rungs",
    "the duty chosen for stored timber, sheets and shelves (long-term), and the slat, rung and sill checks",
    "the sheet slot: clearance under the top rungs, sheets loaded from the end, and the rear posts under leaning sheets",
    "buildability: standing the frames, the order of assembly, access for every screw",
    "any dimension or step a builder would have to guess",
]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    with open(os.path.join(PACK, "manifest.json"), "rb") as f:
        import hashlib
        manifest_sha = hashlib.sha256(f.read()).hexdigest()
    man = json.load(open(os.path.join(PACK, "manifest.json"), encoding="utf-8"))
    files = {}
    for rel in FILES:
        with open(os.path.join(PACK, rel), encoding="utf-8") as f:
            files[rel.replace("../", "")] = f.read()      # AC takes paths inside the pack folder
    dims = {}
    for name in sorted(os.listdir(os.path.join(PACK, "design", "drawings"))):
        text = open(os.path.join(PACK, "design", "drawings", name), encoding="utf-8").read()
        m = re.search(r'<metadata id="ac-pack">(.*?)</metadata>', text, re.S)
        notes = re.findall(r'<text[^>]*>([^<]{12,})</text>', text)
        dims[name] = {"dimensions": json.loads(html.unescape(m.group(1)))["dims"] if m else {},
                      "notes": [html.unescape(n) for n in notes]}
    files["design/drawings/dimensions-and-notes.json"] = json.dumps(dims, indent=1)
    check = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), PACK],
                           capture_output=True, text=True)
    body = {
        "pack_id": man["id"], "revision": man["revision"], "title": man["title"],
        "manifest_sha256": manifest_sha, "commit": sys.argv[2] if len(sys.argv) > 2 else "",
        "location": "packs/%s/%s" % (man["id"], man["revision"]),
        "requested_by": sys.argv[1], "hazard": "moderate",
        "files": files, "check_report": check.stdout[-20000:], "focus": FOCUS,
    }
    json.dump(body, sys.stdout)
    sys.stderr.write("%d files, %d characters\n" % (len(files), sum(len(v) for v in files.values())))


if __name__ == "__main__":
    main()
