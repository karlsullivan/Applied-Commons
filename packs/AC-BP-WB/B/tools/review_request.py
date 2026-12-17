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
    "design/cad/workbench.scad", "okh.yml", "CHANGELOG.md",
    "engineering/calculations/accalc/fasteners.py", "engineering/calculations/accalc/timber.py",
    "engineering/calculations/accalc/statics.py",
]
FOCUS = [
    "racking: rail joints taken as pins and braces as axial members (P06 at the back, P07 at each end, open front); "
    "the force into each frame, brace compression and buckling, leg bending at the brace node, the rail-joint force, "
    "and the top-to-rail screws that carry the top's horizontal force into the frames",
    "HBS 5 x 90 lateral capacity from the ETA-11/0030 yield moment by EN 1995-1-1 8.2.2 (no rope effect), "
    "and the set-out against Table 8.2 at each joint, using the force angle; the tight lines in results.md (rail end, leg edge, end-brace spacing)",
    "the stability check against EN 527-2:2016 (750 N down on the edge) and the push limits stated in the operating guide",
    "buildability: the shelf on the back frame before the front frame is brought up, braces fitted in the rail plane "
    "with the 18 mm spacer and marks, access for every screw",
    "whether the plywood values from a formwork datasheet are a fair basis for generic birch plywood",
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
            files[rel] = f.read()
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
        "requested_by": sys.argv[1], "hazard": "low",
        "files": files, "check_report": check.stdout[-20000:], "focus": FOCUS,
    }
    json.dump(body, sys.stdout)
    sys.stderr.write("%d files, %d characters\n" % (len(files), sum(len(v) for v in files.values())))


if __name__ == "__main__":
    main()
