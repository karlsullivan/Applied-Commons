#!/usr/bin/env python3
"""The check of a technology article (format: AC articles/README.md). The site withholds an article
with a problem (Apollo ac_articles.article_problems); this check finds the same problems before an
article is committed, and, given the material an article job was written from, what that material
does not support.

ERROR: the article cannot be published as it is: no header, the wrong technology, an unknown fact
key, a reference or citation that resolves to nothing, a source the material does not list, a link
to a record the material does not name, a figure, wording about records, or too little text.
WARNING: worth fixing: a paragraph with no citation, a number its cited sources do not hold, a
reference never cited.

    python3 check_article.py ARTICLE.md [MATERIAL.json]

Standard library only, with PyYAML when it is there (a small reader of the header otherwise). It is
given to AC's worker as tools/check_article.py and runs the same in the AC API.
"""
from __future__ import annotations

import json
import re
import sys
from typing import Any

FACTS = ("use", "capacity", "energy", "dependencies", "maintenance", "limits")
MIN_WORDS = 300

#: As Apollo ac_articles.RECORD_TALK: statements about records, fields, reviews and migrations
#: rather than about the technology stay in the research record.
RECORD_TALK = re.compile(
    r"\brecord(?:'s|s)?\b.{0,40}\b(?:lists?|contains?|states?|is missing|has no|field|array|empty)\b"
    r"|\b(?:failure_modes|external_dependencies|evidence_maturity|safety_critical|"
    r"conventional_alternative|bootstrap_min|bootstrap_max)\b"
    r"|\[\s*\]|\bstate (?:SUPPORTED|INFERRED|CONFLICTED|UNKNOWN)\b"
    r"|\bthe (?:record|description|implementation record) (?:states|says|lists|is missing)\b"
    r"|\b(?:graph review|graph update|migration \d+|update \d{3,}|job \d{3,}|findings? \d{3,})\b", re.I)
#: How the text was made rather than what the technology is (articles/README.md).
PROCESS_TALK = re.compile(r"\b(?:the|these|our|research|review) findings?\b|\bthe material\b"
                          r"|\bApplied Commons(?:'s)? (?:research|record|review)\b", re.I)
CITE = re.compile(r"\[@([^\]]+)\]")
LINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]")
FIGURE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


# ---- the header -------------------------------------------------------------------------

def _scalar(text: str) -> Any:
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        inner = text[1:-1]
        return inner.replace('\\"', '"').replace("\\\\", "\\") if text[0] == '"' else inner.replace("''", "'")
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return text


def _flow(text: str) -> dict:
    """{a: "x", b: y}, quoted values may hold commas and colons."""
    out, body = {}, text.strip()[1:-1]
    for m in re.finditer(r"\s*([A-Za-z0-9_-]+)\s*:\s*(\"(?:[^\"\\]|\\.)*\"|'(?:[^']|'')*'|[^,]*)\s*(?:,|$)", body):
        out[m.group(1)] = _scalar(m.group(2))
    return out


def _mini_yaml(text: str) -> dict:
    """The block mappings, scalars and flow mappings an article header uses."""
    root: dict = {}
    stack = [(-1, root)]
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        m = re.match(r"\s*([A-Za-z0-9_.-]+)\s*:\s*(.*)$", line)
        if not m:
            raise ValueError(f"cannot read header line {raw.strip()!r}")
        while stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        key, value = m.group(1), m.group(2).strip()
        if value and value[0] not in "\"'{" and " #" in value:
            value = value.split(" #")[0].rstrip()
        elif value.startswith("{"):
            value = re.sub(r"(\})\s+#.*$", r"\1", value)
        if not value:
            parent[key] = {}
            stack.append((indent, parent[key]))
        elif value.startswith("{"):
            parent[key] = _flow(value)
        else:
            parent[key] = _scalar(value)
    return root


def split(text: str) -> tuple[dict, str]:
    """(header, body) of an article file, as Apollo reads it."""
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", text, re.S)
    if not m:
        raise ValueError("no YAML header between --- lines")
    try:
        import yaml
        head = yaml.safe_load(m.group(1)) or {}
    except ImportError:
        head = _mini_yaml(m.group(1))
    except Exception as exc:  # a header PyYAML cannot read is unreadable on the site too
        raise ValueError(f"the header is not valid YAML: {str(exc)[:200]}") from exc
    if not isinstance(head, dict):
        raise ValueError("the header is not a mapping")
    return json.loads(json.dumps(head, default=str)), m.group(2)


# ---- the material an article job was given ----------------------------------------------

def _norm_url(url: Any) -> str:
    return re.sub(r"/+$", "", str(url or "").strip().replace("http://", "https://").split("#")[0])


def _numbers(text: str) -> set[str]:
    """Numbers of two or more digits or with a decimal, thousands run together (1 110 = 1,110 = 1110)."""
    text = re.sub(r"(?<=\d)[ \u00a0\u202f,](?=\d{3}\b)", "", str(text))
    out = set()
    for n in NUMBER.findall(text):
        n = n.replace(",", ".")
        if len(n.replace(".", "")) >= 2 or "." in n:
            out.add(n.rstrip("0").rstrip(".") if "." in n else n)
    return out


def _backing(material: dict) -> dict[str, str]:
    """For each source key, the text it backs in the material: its own claims and the findings of
    the research that read it, and its title (a standard's number, a model's size)."""
    text: dict[str, list[str]] = {k: [str(s.get("title", ""))] for k, s in
                                  (material.get("sources") or {}).items() if isinstance(s, dict)}
    for c in material.get("claims") or []:
        text.setdefault(c.get("source"), []).append(str(c.get("text", "")))
    for group in material.get("research") or []:
        found = " ".join(str(f.get("text", "")) for f in group.get("findings") or [])
        for key in group.get("sources") or []:
            text.setdefault(key, []).append(found)
    return {k: " ".join(v) for k, v in text.items()}


# ---- the check ----------------------------------------------------------------------------

def _blocks(body: str) -> list[tuple[int, str]]:
    """Paragraphs and list items, with the line each starts on; headings, tables, figures and notes
    of one line are left out."""
    out, cur, start = [], [], 0
    for n, line in enumerate(body.splitlines() + [""], 1):
        s = line.strip()
        item = re.match(r"(?:[-*]|\d+\.)\s", s)
        if not s or s.startswith(("#", "|", "!", "<div")) or item:
            if cur:
                out.append((start, " ".join(cur)))
            cur = []
            if item:
                cur, start = [s], n
            continue
        if not cur:
            start = n
        cur.append(s)
    return out


def check(text: str, code: str | None = None, material: dict | None = None,
          known: set | None = None) -> dict[str, list[str]]:
    """{"errors": [...], "warnings": [...]} for one article. ``material``: the input of the job that
    wrote it (sources, claims, research, links). ``known``: the record codes that exist (a
    capability's as cap:<code>), for an article checked against the live graph."""
    errors, warnings = [], []
    text = text.replace("\r\n", "\n")
    try:
        head, body = split(text)
    except ValueError as exc:
        return {"errors": [str(exc)], "warnings": []}
    off = text.count("\n") - body.count("\n")  # lines above the body: reported lines are the file's
    if code and head.get("technology") != code:
        errors.append(f"technology is {head.get('technology')!r}, not {code!r}")
    if not re.fullmatch(r"[A-Z]", str(head.get("revision", ""))):
        errors.append("revision must be one capital letter")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(head.get("date", ""))):
        errors.append("date must be YYYY-MM-DD")
    refs = head.get("references") or {}
    if not isinstance(refs, dict) or not refs:
        errors.append("references must name at least one source")
        refs = {}
    sources = (material or {}).get("sources") or {}
    urls = {_norm_url(s.get("url")): k for k, s in sources.items() if s.get("url")}
    records = {s["record"]: k for k, s in sources.items() if s.get("record")}
    via: dict[str, str] = {}  # reference id -> material source key
    for rid, r in refs.items():
        if not isinstance(r, dict) or not (r.get("source") or (r.get("title") and r.get("url"))):
            errors.append(f"reference {rid!r} needs a source record key, or a title and a url")
            continue
        if material is not None:
            hit = records.get(r.get("source")) if r.get("source") else urls.get(_norm_url(r.get("url")))
            if hit is None:
                errors.append(f"reference {rid!r} ({r.get('source') or r.get('url')}) is not a source "
                              "in the material")
            else:
                via[rid] = hit
    cited: set[str] = set()

    def cites(spec: str, where: str) -> list[str]:
        got = []
        for part in spec.split(";"):
            rid = part.strip().lstrip("@").partition(",")[0].strip()
            if rid not in refs:
                errors.append(f"{where}: citation of unknown reference {rid!r}")
            else:
                cited.add(rid)
                got.append(rid)
        return got

    facts = head.get("facts") or {}
    if not isinstance(facts, dict):
        errors.append("facts must be a mapping")
        facts = {}
    for key, f in facts.items():
        if key not in FACTS:
            errors.append(f"fact {key!r} is not one of {', '.join(FACTS)}")
        elif not isinstance(f, dict) or not f.get("text"):
            errors.append(f"fact {key!r} needs a text")
        elif not f.get("cite"):
            errors.append(f"fact {key!r} needs a cite")
        else:
            cites(str(f["cite"]), f"fact {key}")
    if len(facts) < 3:
        warnings.append("fewer than three facts: the capability pages compare use, capacity, energy, "
                        "dependencies, maintenance and limits")
    links = set(((material or {}).get("links") or {}).keys())
    backing = _backing(material) if material is not None else {}
    for n, line in enumerate(body.splitlines(), 1 + off):
        for spec in CITE.findall(line):
            cites(spec, f"line {n}")
        for target in LINK.findall(line):
            target = target.strip()
            if material is not None and target not in links:
                errors.append(f"line {n}: link to {target!r}, which the material does not name")
            elif (known is not None and (":" not in target or target.startswith("cap:"))
                  and target not in known):
                errors.append(f"line {n}: link to unknown {target!r}")
        if material is not None and set(FIGURE.findall(line)) - set(material.get("figures") or []):
            errors.append(f"line {n}: figures are drawn separately, not in this job")
        plain = CITE.sub("", LINK.sub("", line))
        if RECORD_TALK.search(plain):
            errors.append(f"line {n} talks about records")
        elif PROCESS_TALK.search(plain):
            warnings.append(f"line {n} says how the text was made, not what the technology is")
    words = len(CITE.sub("", body).split())
    if words < MIN_WORDS:
        errors.append(f"the text has {words} words; an article needs at least {MIN_WORDS}")
    if not re.search(r"^## \S", body, re.M):
        errors.append("the text has no '## ' section")
    for start, block in _blocks(body):
        start += off
        specs = CITE.findall(block)
        if not specs:
            if len(block.split()) >= 12:
                warnings.append(f"line {start}: a statement with no citation")
            continue
        if material is None:
            continue
        held = " ".join(backing.get(via.get(rid), "") for spec in specs for rid in
                        (p.strip().lstrip("@").partition(",")[0].strip() for p in spec.split(";")))
        missing = sorted(_numbers(CITE.sub("", block)) - _numbers(held))
        if missing:
            warnings.append(f"line {start}: {', '.join(missing[:6])} not found in what the cited sources "
                            "back; a value worked out here says so in words")
    for rid in sorted(set(refs) - cited):
        warnings.append(f"reference {rid!r} is never cited")
    return {"errors": list(dict.fromkeys(errors)), "warnings": list(dict.fromkeys(warnings))}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    text = open(argv[0], encoding="utf-8").read()
    material = json.load(open(argv[1], encoding="utf-8")) if len(argv) > 1 else None
    if material is not None and "material" in material:  # the whole job input
        material = material["material"]
    code = (material or {}).get("technology", {}).get("code") if material else None
    res = check(text, code, material)
    for e in res["errors"]:
        print("ERROR", e)
    for w in res["warnings"]:
        print("WARNING", w)
    print(f"{len(res['errors'])} errors, {len(res['warnings'])} warnings")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
