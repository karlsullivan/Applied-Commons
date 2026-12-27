"""Technology articles drafted by AC's worker (maintainer 2026-12-27, Phase 2 article pilot; annex
decision 11): the published text of a technology, written from what Applied Commons holds on it,
as ``articles/<code>.md`` (format: AC articles/README.md).

A pilot technology with enough sourced material gets one build-pack job in the format
``ac-article/1``: the worker writes the article from a compact input (the record, its claims with
their sources, its findings with the sources their research read, the records it may link to) and
no web research, checks it with ``articlecheck`` and returns the file. The result is refused when
the check finds an error; its warnings are kept with it. The draft run exports a returned article
into the AC repository and the site publishes it as not yet independently reviewed. A pilot
technology with too little material gets one research question first.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

import articlecheck
from knowledge import _clip, _finding_sources

FORMAT = "ac-article/1"
KEY = "build-pack:article"
PRIORITY = 0.85
ATTEMPTS = 2  # article jobs of one technology before it waits for the maintainer
MIN_SOURCED = 8  # sourced statements on a technology before its article is drafted
MIN_SOURCES = 5  # from at least this many sources
MAX_FINDINGS, MAX_CLAIMS, SOURCES_PER_JOB, MAX_SOURCES = 40, 30, 12, 60
MAX_CHARS = 60_000

#: The pilot (annex decision 11): the 12 marked technologies and the generator set, workholding,
#: timber preparation, extraction and the generator comparison first, then the woodshop, timber,
#: aquaponics and power.
PILOT = ("ws-fixture-tables", "ws-timber-workbenches", "timber-air-drying", "timber-solar-kiln",
         "ws-dust-extraction", "elec-engine-generation", "wood-hand-and-power-tools",
         "timber-mechanised-sawmilling", "ws-cnc-routing", "food-aquaponics-decoupled",
         "proc-diffused-aeration", "elec-battery-system", "elec-transfer-switching")

GUIDE = """# Article format (Applied Commons articles/README.md)

One file: a YAML header between --- lines, then the text in Markdown.

```yaml
---
technology: <code>            # the technology's code, exactly
revision: A
date: <YYYY-MM-DD>
facts:                         # short cited values; use, capacity, energy, dependencies, maintenance, limits
  use: {text: "What it is used for.", cite: "s3, p. 4"}
  capacity: {text: "Its range of output or size.", cite: "s1, Table 2; s5"}
references:                    # every source cited, by its key in material.sources
  s1: {title: "<the source's title>", url: "<its url, exactly as in material.sources>", type: manual}
  s4: {source: <record key>}   # for a source that gives a 'record' key
---
```

type is one of book, manual, standard, paper, patent, web.

Text:

- The text before the first `## ` heading is the introduction: what the technology is, in two or three sentences.
- `## Heading` starts a section, `### Heading` a subsection.
- Citations: `[@s1, p. 37]`, or several: `[@s1, p. 14; @s4, Table 2]`. The locator (page, section, table) comes from the claim or finding when it gives one.
- Links: `[[<code>]]` or `[[<code>|text]]` and `[[cap:<code>]]`, only to records in material.links.
- `> **Safety.** ...` for a safety note. Lists, pipe tables, **bold** and *italic* as usual. No figures, no HTML other than sub and sup.

The text says what the technology is and how to use it. It never says what a record holds, what a review found or how the research was done.
"""

_TOOL = Path(articlecheck.__file__).read_text(encoding="utf-8")


def is_article(payload: dict | None) -> bool:
    return (payload or {}).get("format") == FORMAT


def _url(u: Any) -> str:
    return articlecheck._norm_url(u)


def material(cur, tech: dict) -> dict[str, Any]:
    """What the article of ``tech`` (an implementations row with capability_code, capability_name
    and capability_purpose) is written from."""
    sources: dict[str, dict] = {}
    by_url: dict[str, str] = {}

    def key_of(url: Any, title: Any, record: str | None = None) -> str | None:
        u = _url(url)
        if not u:
            return None
        if u not in by_url:
            if len(sources) >= MAX_SOURCES:
                return None
            k = f"s{len(sources) + 1}"
            by_url[u] = k
            sources[k] = {"title": _clip(title or url, 200), "url": str(url).strip(),
                          **({"record": record} if record else {})}
        return by_url[u]

    claims: list[dict] = []
    seen: set[str] = set()
    cur.execute("SELECT findings FROM graph_reviews WHERE subject_type = 'implementation' "
                "AND subject_id = %s ORDER BY id DESC", (tech["id"],))
    for r in cur.fetchall():
        for f in r["findings"] or []:
            if (not isinstance(f, dict) or f.get("verdict") != "confirmed" or not f.get("claim")
                    or not f.get("source_url") or f.get("attribute") == "evidence_maturity"):
                continue
            text = _clip(f["claim"], 400)
            k = key_of(f["source_url"], f.get("source_title") or f["source_url"])
            if k and text not in seen and len(claims) < MAX_CLAIMS:
                seen.add(text)
                claims.append({"text": text, "source": k, "locator": _clip(f.get("locator"), 120)})
    cur.execute("SELECT a.attribute, a.value, a.locator, a.basis, s.key, s.title, s.uri "
                "FROM graph_assessments a JOIN graph_sources s ON s.id = a.source_id "
                "WHERE a.subject_type = 'implementation' AND a.subject_id = %s AND a.state = 'SUPPORTED' "
                "AND s.uri IS NOT NULL ORDER BY a.attribute, a.id", (tech["id"],))
    for a in cur.fetchall():
        k = key_of(a["uri"], a["title"], a["key"])
        text = _clip(f"{a['attribute']}: {json.dumps(a['value'], ensure_ascii=False)}"
                     + (f" ({a['basis']})" if a["basis"] else ""), 400)
        if k and text not in seen and len(claims) < MAX_CLAIMS:
            seen.add(text)
            claims.append({"text": text, "source": k, "locator": _clip(a["locator"], 120)})
    # Findings on the technology, then on its designs, then on its capability (which may be about
    # other technologies of it); each group says what its findings are about.
    cur.execute("SELECT f.id, f.finding, f.job_id, d.code AS design, "
                "CASE WHEN f.subject_implementation_id = %s THEN 0 WHEN d.id IS NOT NULL THEN 1 ELSE 2 END AS rank "
                "FROM findings f LEFT JOIN implementations d ON d.id = f.subject_implementation_id "
                "AND d.technology_id = %s "
                "WHERE (f.subject_implementation_id = %s OR d.id IS NOT NULL OR f.subject_capability_id = %s) "
                "AND f.status NOT IN ('superseded', 'disputed', 'rejected') "
                "ORDER BY rank, f.confidence DESC NULLS LAST, f.id LIMIT %s",
                (tech["id"], tech["id"], tech["id"], tech["capability_id"], MAX_FINDINGS))
    rows = cur.fetchall()
    read = _finding_sources(cur, sorted({r["job_id"] for r in rows if r["job_id"]}), SOURCES_PER_JOB)
    groups: dict[Any, dict] = {}
    for r in rows:
        about = (tech["code"], r["design"], f"cap:{tech['capability_code']}")[r["rank"]]
        keys = [k for k in (key_of(s["uri"], s["title"]) for s in read.get(r["job_id"], [])) if k]
        g = groups.setdefault((r["job_id"], about), {"about": about, "sources": keys, "findings": []})
        g["findings"].append({"id": r["id"], "text": _clip(r["finding"], 500)})
    research = [g for g in groups.values() if g["sources"]]
    links = {tech["code"]: tech["name"], f"cap:{tech['capability_code']}": tech["capability_name"]}
    cur.execute("SELECT code, name FROM implementations WHERE technology_id = %s AND status <> 'rejected' "
                "ORDER BY status = 'approved' DESC, code LIMIT 30", (tech["id"],))
    links.update({r["code"]: r["name"] for r in cur.fetchall()})
    cur.execute("SELECT i.code, i.name FROM technology_relations r JOIN implementations i "
                "ON i.id = CASE WHEN r.technology_id = %s THEN r.related_id ELSE r.technology_id END "
                "WHERE r.status = 'active' AND %s IN (r.technology_id, r.related_id) "
                "AND i.status <> 'rejected' ORDER BY i.code", (tech["id"], tech["id"]))
    links.update({r["code"]: r["name"] for r in cur.fetchall()})
    return {
        "technology": {"code": tech["code"], "name": tech["name"],
                       "description": tech.get("description") or "",
                       "failure_modes": list(tech.get("failure_modes") or [])[:20],
                       "safety_critical": bool(tech.get("safety_critical")),
                       "capability": {"code": tech["capability_code"], "name": tech["capability_name"],
                                      "outcome": tech.get("capability_purpose") or ""}},
        "sources": sources, "claims": claims, "research": research, "links": links,
    }


def sourced(m: dict) -> int:
    """Statements the material backs with a source, about the technology or its designs."""
    return len(m["claims"]) + sum(len(g["findings"]) for g in m["research"]
                                  if not g["about"].startswith("cap:"))


def ready(m: dict) -> bool:
    """Enough material for an article: MIN_SOURCED statements on the technology from MIN_SOURCES
    sources."""
    own = {c["source"] for c in m["claims"]} | {k for g in m["research"] if not g["about"].startswith("cap:")
                                                for k in g["sources"]}
    return sourced(m) >= MIN_SOURCED and len(own) >= MIN_SOURCES


def job_input(m: dict, today: datetime.date | None = None) -> dict[str, Any]:
    t = m["technology"]
    date = (today or datetime.date.today()).isoformat()
    return {
        "format": FORMAT, "technology": t["code"], "revision": "A", "date": date,
        "workstream": "articles", "material": m,
        "maintainer_focus": {"focus": f"article pilot: {t['code']}", "note": "", "pick": False},
        "tools": {"check_article.py": _TOOL, "ARTICLE-GUIDE.md": GUIDE},
        "instructions": (
            f"Write the Applied Commons article on {t['name']} ({t['code']}), revision A, dated {date}: "
            "the page from which a reader understands the technology, decides whether it suits the job, "
            "and uses and maintains it. Work only from 'material': do not search the web, and state "
            "nothing the material does not support. material.claims are statements, each backed by the "
            "source it names. material.research groups findings with the sources the research that "
            "produced them read, and says what they are about: the technology, one of its designs, or "
            "its capability (cap:..., where a finding may concern another technology: use it only to "
            "compare). Cite a finding only to a source it names (by title, author, standard "
            "or organisation); a finding that names none may be cited to its group's source only when "
            "the group lists one source; otherwise leave it out. The technology's description and "
            "failure modes are what Applied Commons holds: use them for scope and order, never as a "
            "citation. Every statement of fact carries a citation to a key of material.sources; a "
            "value worked out from cited figures says so in words. Never invent a source, a number or "
            "a quotation. Sections, in this order where the material allows: how it works; when to "
            "choose it, against its alternatives; performance and limits; hazards and safe use; use; "
            "maintenance. About 800 to 2,000 words, plain short sentences, metric units first. "
            "'tools' holds ARTICLE-GUIDE.md (the file format: read it first) and check_article.py. "
            "Save the article as article.md, the input's 'material' as material.json and "
            "check_article.py beside them, and run 'python3 check_article.py article.md "
            "material.json' until it reports no ERROR; then fix what each WARNING shows (a "
            "statement with no citation, a number its cited sources do not hold). Put in 'gaps' "
            "what the article needed and the material did not give. Write the result with a short "
            "script (json.dump) so the article text is escaped correctly."),
        "output_format": (
            '{"summary": "<what the article covers, and what the material could not support>", '
            f'"article": "<the full text of articles/{t["code"]}.md>", '
            '"gaps": ["<topic: what the material lacks>"]}'),
    }


class ArticleResult(BaseModel):
    summary: str = Field(min_length=10, max_length=4000)
    article: str = Field(min_length=200, max_length=MAX_CHARS)
    gaps: list[str] = Field(default_factory=list)

    @field_validator("gaps", mode="before")
    @classmethod
    def _gaps(cls, value):
        if not isinstance(value, list):
            return []
        return [str(v)[:800] for v in value if str(v).strip()][:40]


def validate_article(payload: dict, output: dict) -> dict[str, Any]:
    """The returned article, checked against the material it was written from: an error refuses
    the result (the worker tries again); warnings are kept with it."""
    result = ArticleResult(**output)
    text = result.article.replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"
    found = articlecheck.check(text, payload.get("technology"), payload.get("material"))
    head = articlecheck.split(text)[0] if not found["errors"] else {}
    if not found["errors"] and str(head.get("revision")) != str(payload.get("revision", "A")):
        found["errors"].append(f"revision must be {payload.get('revision', 'A')}")
    if found["errors"]:
        raise ValueError("the article does not pass check_article.py: " + "; ".join(found["errors"][:8]))
    return {**output, "summary": result.summary, "article": text, "gaps": result.gaps,
            "warnings": found["warnings"]}


def code_of(unit_key: str) -> str:
    m = re.fullmatch(rf"{re.escape(KEY)}:([a-z0-9-]+):\d+", unit_key or "")
    return m.group(1) if m else ""
