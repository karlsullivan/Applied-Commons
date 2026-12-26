#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the JSON body of an independent-review request for this pack revision.

    python3 tools/review_request.py REQUESTED_BY [COMMIT] > request.json

Send it to AC's POST /packs/reviews/requests. It carries the pack's text
files, the calculation library modules the new checks rely on (fasteners, wind),
the drawings' dimension metadata and a fresh check report; not the build and
check scripts, the CAD source, the SVG, STL or DXF, or the offline page, and
not the manifest's file list, all of which would pass the request's size limit.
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
    "okh.yml", "CHANGELOG.md",
    "engineering/calculations/accalc/__init__.py", "engineering/calculations/accalc/fasteners.py",
    "engineering/calculations/accalc/wind.py",
]


FOCUS = [
    "wind: the cpe values used (results.md, EN 1991-1-4 Tables 7.1, 7.3a and 7.3b), the snow and wind values against the Estonian national annexes, and the uplift and overturning cases in calc.py",
    "load combinations (design-basis.md) and whether each check uses the right one and load duration",
    "the end-wall racking model (perforated shear wall, not Eurocode 5) and the hold-down at the door and centre studs",
    "the anchoring: anchor force, strap angle, plate bolts in the skid, the proof load T5 at 1.25 times the design tension, and the loss of one windward anchor (not designed for)",
    "the fastener set-out against EN 1995-1-1 Table 8.2 and 8.4 for each joint and force direction (results.md) and whether the drawings show the positions a builder needs",
    "towing: start-up pull, bridle, skid bending over a hollow, and the assumption that the free bridle apex does not rack the house",
    "the roll-away nest: floor slope, egg gap, channel, and whether eggs break or hens lay in the channel",
    "welfare rules: density, perches, nests, pop hole and ventilation against the cited articles of Regulation (EU) 2020/464 and Directive 1999/74/EC (used as guidance), the decision to have no ramp at a 225 mm sill, and predator-proofing",
    "engineering/review.md: whether this revision resolves each finding of review 1 (job 1489), including the citation finding it does not accept",
    "calc.py on the calculation library: whether it reproduces revision A except where CHANGELOG says, and the HBS 5 x 45 nest screws on their ETA values",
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
    # The manifest's file list (paths and hashes) is no use to a reviewer and would pass the size limit;
    # manifest_sha256 identifies the whole file.
    trimmed = dict(man, files="%d entries (paths, sha256, roles) omitted from this request" % len(man["files"]))
    files["manifest.json"] = json.dumps(trimmed, indent=1)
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
