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
    "design/cad/drying-rack.scad", "okh.yml", "research/G-01-adopt-screen.md",
]
FOCUS = [
    "the duty: green density, and the snow and wind values, which are assumed until read from the Estonian national annexes",
    "revision D's uplift path, new: sheet, roofing screw in a valley, purlin, one wide-head screw through the seats into the bearer, strap, anchor; check PURLIN-HEAD, PURLIN-HOLD, CROSSING-COMBINED, SETOUT-AXIAL, SHEET-SCREW-HOLD and SHEET-PULL-OVER by hand",
    "the screw values taken from ETA-23/0747 and scaled to C18, and the c_p values from EN 1991-1-4 Table 7.6",
    "the anchors: a paving flag in a backfilled hole holding by the weight over it, the rod on the strap line, the checks ANCHOR-SOIL to ANCHOR-CLEAR, the build order (anchors before pads) and the proof test T4",
    "roof hold-down: uplift on the canopy, strap tension at its angle, and the strap loop round each bearer end",
    "stability of a dried, roofed stack in wind: tipping about the leeward piers, sliding on the gravel, the stops under the beams",
    "screw set-out against EN 1995-1-1 Table 8.2 with the force directions assumed in results.md, and whether one screw per crossing is acceptable",
    "the treated 95 x 95 beams and bearers: grade, use class, bending over the piers and under uplift",
    "the roof sheet's span and overhang against a seller's table; working at height when fitting the roof",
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
