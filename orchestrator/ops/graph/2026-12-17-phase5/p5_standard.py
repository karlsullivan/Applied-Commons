#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Phase 5: propose the engineering-pack contract as a revision of ac-build-pack-docs.

    python3 p5_standard.py [--apply] [API]

Posts a proposed standard ac-build-pack-docs-v2 that supersedes ac-build-pack-docs once the
maintainer approves it (after its verification). Without --apply, prints the proposal.
Rollback: POST /standards/{id}/decision {"decision": "rejected"}.
"""
import json
import sys
import urllib.request

API = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8100")

SPEC = (
    "An Applied Commons engineering pack is one revision of one design, kept in packs/<ID>/<revision>/ of the AC "
    "repository and not edited after release: a change makes a new revision. Its manifest.json (schema "
    "ac-pack-manifest/0.2) declares every deliverable below as a path in the pack, as not applicable with a rationale, "
    "or as missing with the same reason in status.blockers: design basis (design-basis.md with a Requirements table "
    "stating intended application, required performance, capacity and working envelope, operating environment, duty "
    "cycle, accuracy and tolerances, available materials and components, manufacturing constraints, maintenance "
    "requirements, safety requirements, cost constraints and acceptance criteria); general arrangement and dimensioned "
    "drawings; assembly views; editable CAD source (OpenSCAD, FreeCAD or KiCad) with a neutral export (STEP or STL) and "
    "DXF for cut parts; schematics; quantified BOM with material specifications and substitutes; cut list and stock "
    "plan; tooling and competencies; calculations (calc.py, using the AC calculation library for every method it has, "
    "with results); construction instructions; costs with price date and basis; procurement; commissioning and "
    "acceptance tests derived from the requirements; operating guide; maintenance; risk assessment with hazards and "
    "limits; quality control; validation records (commissioning/test-record.csv and evidence/); review record; "
    "changelog; licence; nameplate; Open Know-How okh.yml; offline pack.html; and a printable PDF at release. Every "
    "drawing, figure, CAD source, instruction, test, guide and results file states '<ID> revision <R>'; results.json "
    "carries the manifest's revision and parameter hash; a citation of another pack names a revision that exists. Test "
    "records have the columns test, date, tester, revision, as_built_changes, measured, predicted_or_limit, result, "
    "notes; a pass or fail needs a date, a tester, a measurement and evidence files. packs/check_packs.py and each "
    "pack's tools/check.py check this deterministically: a pass means the pack is complete and consistent, not that "
    "the design is adequate. Content follows DIN SPEC 3105-1. Licences: CERN-OHL-S-2.0 hardware, GPL-3.0-or-later "
    "software, CC BY-SA 4.0 documentation, or the source design's licence. Nameplate on every built unit: pack ID and "
    "revision, licence, ratings, maker and build date, a link to the pack, and ISO 7010 signs where a hazard exists; "
    "market marking rules (CE marking in the EU) apply as well."
)

PROPOSAL = {
    "code": "ac-build-pack-docs-v2",
    "name": "Engineering pack contract (DIN SPEC 3105-1, Open Know-How), revision consistency and nameplate",
    "kind": "other",
    "spec": SPEC,
    "rationale": (
        "Controlling instruction sections 12, 13 and 22 stage 3, and retained section 25: one contract for what an AC "
        "engineering pack holds, checked by code rather than by review. The first version named STEP plus FreeCAD or "
        "KiCad, which the packs do not use (they are OpenSCAD), had no requirements or revision rule, and covered "
        "modules, which are now parts of designs. Packs on manifest schema 0.1 are checked against the deliverables "
        "they were built with; new revisions use 0.2."),
    "used_by": ["every AC engineering pack revision on manifest schema ac-pack-manifest/0.2",
                "packs/check_packs.py"],
    "supersedes": "ac-build-pack-docs",
    "note": "Maintainer instruction 2026-12-17 (phase 5, applied by Claude Code): the engineering-pack contract.",
}


def main():
    assert len(SPEC) <= 3000, len(SPEC)
    if "--apply" not in sys.argv:
        print(json.dumps(PROPOSAL, indent=1))
        print("spec length", len(SPEC))
        return
    req = urllib.request.Request(API + "/standards", data=json.dumps(PROPOSAL).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as r:
        print(r.status, r.read().decode())


if __name__ == "__main__":
    main()
