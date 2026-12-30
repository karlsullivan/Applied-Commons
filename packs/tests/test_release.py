"""packs/release.py: the parts that can go wrong without anyone seeing it."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import release  # noqa: E402

MAN = {"id": "AC-BP-XX", "revision": "A", "title": "Thing & more", "parameters_sha256_12": "0" * 12, "status": {"release": "draft"},
       "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0"}}


def test_a_revision_that_was_not_reviewed_is_refused(tmp_path):
    (tmp_path / "manifest.json").write_text(json.dumps(MAN), encoding="utf-8")
    rel = tmp_path / "rel.json"
    rel.write_text(json.dumps({"date": "2026-12-30", "reviewed_manifest_sha256": "f" * 64}), encoding="utf-8")
    with pytest.raises(SystemExit, match="not the revision that was reviewed"):
        release.main(["release.py", str(tmp_path), str(rel)])


def test_the_nameplate_escapes_and_refuses_too_many_lines():
    rel = {"date": "2026-12-30", "rating": ["Load < 5 kg."]}
    svg = release.nameplate(MAN, rel)
    assert "Thing &amp; more" in svg and "Load &lt; 5 kg." in svg and "AC-BP-XX revision A" in svg
    with pytest.raises(SystemExit):
        release.nameplate(MAN, dict(rel, rating=["x"] * 5))


def test_the_cost_line_names_what_has_no_price():
    cost = {"complete": False, "known_total_eur": 10, "region": "Estonia, retail", "price_date": "2026-12-29", "unknown_items": ["GLUE"]}
    assert release.cost_line(cost) == ("Total unknown: 10.00 EUR for the priced lines, plus 1 line without a price (GLUE). "
                                       "Estonia, retail, prices checked 2026-12-29.")


def test_a_command_block_keeps_its_lines():
    assert release.md_to_html("Run:\n\n```\na <x>\n\nb\n```\nThen.") == "<p>Run:</p>\n<pre>a &lt;x&gt;\n\nb</pre>\n<p>Then.</p>"
