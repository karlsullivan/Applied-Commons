# Engineering packs

Use [Engineering pack data v1](engineering-data.md) for new revisions.

Each `AC-BP-XX/<revision>/` folder is one revision of one AC design, complete for offline workshop use. A released revision is not edited; a change makes a new revision. A draft revision that a later one replaced before release, and that no other pack cites, is in the git history, not here.

What a pack holds is the standard `ac-build-pack-docs` (version 2 from manifest schema `ac-pack-manifest/0.2`). Calculations use the [calculation library](../calc/README.md). Anyone who builds a pack reports with [IMPLEMENTATION-REPORT.md](IMPLEMENTATION-REPORT.md) and the pack's `commissioning/test-record.csv`.

Check every revision (revision consistency, citations, the deliverables contract, test records, and each pack's own `tools/check.py`):

    python3 packs/check_packs.py --own
    python3 packs/tests/test_check_packs.py

Unresolved issues are listed in `OPEN` in `check_packs.py`, with what fixes each.
