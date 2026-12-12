"""Research workers are told about the practical-document libraries
(maintainer decision 2026-12-12); no database needed."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))

import research  # noqa: E402

LIBRARIES = ["naldc.nal.usda.gov", "Canada Plan Service", "ndsu.edu", "practicalaction.org",
             "villageearth.org", "CD3WD", "newalchemists.net", "gutenberg.org", "runeberg.org",
             "digar.ee", "searchwhole.earth"]


def test_every_library_is_named_with_a_licence_caution():
    for name in LIBRARIES:
        assert name in research.LIBRARIES
    assert "licence" in research.LIBRARIES


def test_a_research_job_carries_the_libraries():
    payload = research.need_brief_input(
        {"name": "Food storage", "layer": 1, "scope": "Keeping harvests through winter."})
    assert research.LIBRARIES in payload["instructions"]
