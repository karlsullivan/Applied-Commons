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
    "design/cad/outfeed.scad", "okh.yml", "CHANGELOG.md",
    "engineering/calculations/accalc/fasteners.py", "engineering/calculations/accalc/timber.py",
    "engineering/calculations/accalc/statics.py", "engineering/calculations/accalc/method.py",
    "LICENSE.md", "ATTRIBUTION.md",
]
FOCUS = [
    "the split top: the point load beside a gap (effective width patch + span/4, capped at the narrowest panel), "
    "the panels as simply supported strips over each span of a two-span top, and the middle rail's share 1.25 q s",
    "racking with the top split by the gaps: a middle panel's push reaching the back rail through its own screws, "
    "its twist carried by the front and back rails bending flat (RACK-SPLIT), and the panel screws (RACK-TOP-SCREWS); "
    "the WB C braces, legs and rail joints as before",
    "the middle legs and middle rail: joints, set-out and clearance from the corner joints and the shelf",
    "the levelling feet: the rating check, the M10 stud in bending, the T-nut in the legs' end grain, and stability "
    "taken about the feet's centrelines",
    "use at the saw: the 1 to 3 mm drop, the take-off reach against HSE's 1200 mm, the gaps' clearance for bars and "
    "runners, and whether setting the height and aligning the gaps (instructions step 9, test T8) is clear enough to do",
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
    left = sorted({f["path"] for f in man["files"]} - set(files))
    FOCUS.append("declared in the manifest and in the pack, but left out of this request for size: " + ", ".join(left))
    FOCUS.append("design/drawings/dimensions-and-notes.json is made for this request from the drawings; it is not a pack file")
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
