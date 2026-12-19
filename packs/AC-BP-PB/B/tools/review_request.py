#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the JSON body of an independent-review request for this pack revision.

    python3 tools/review_request.py REQUESTED_BY [COMMIT] > request.json

Send it to AC's POST /packs/reviews/requests. It carries the pack's text
files, the check script and the copied calculation library (not the build
script, which alone would pass the request's size limit, the drawings' SVG, the
STL or DXF, or the offline page), the drawings' dimension
metadata, and a fresh check report.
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
    "design/cad/bench.scad", "okh.yml", "CHANGELOG.md",
    "engineering/calculations/accalc/__init__.py", "engineering/calculations/accalc/fasteners.py",
    "engineering/calculations/accalc/timber.py", "engineering/calculations/accalc/statics.py",
    "tools/check.py",
]
FOCUS = [
    "the corner joints: the upper long rail's reaction carried by 4 screws into the side leg and 1 into the end leg (JOINT-VERT, the governing check), and whether calc.py models the drawn twin-leg corner",
    "wet service: service class 3, the treated timber's strength class (C18 design basis, C24 sensitivity; the priced listing is ungraded), stainless screws, rot traps at the slat-to-rail contact and the leg feet",
    "material values: EN 338:2016 Table 1 (not earlier editions) and the national-annex run in results.md (gamma_M and k_cr are nationally determined)",
    "the screw set-out in results.md against the predrilled column of EN 1995-1-1 Table 8.2",
    "engineering/review.md: whether this revision resolves each finding of reviews 1 and 2 (jobs 1482 and 1729), in particular the tray layouts (which side runs along the bench) and the graded-timber and VAT statements in procurement.md",
    "calc.py on the calculation library (engineering/calculations/accalc): whether it reproduces revision A's results and the library functions match EN 1995-1-1",
    "the braced end frames: the brace marked from the frame, its one screw per end, and the tie screws driven past the brace",
    "the duty: 100 kg/m2 of wet trays and a 100 kg point load, and the empty-bench push limits in the operating guide",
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
