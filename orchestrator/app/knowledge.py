"""The technical knowledge that applies to a record, with what it inherits
(final redevelopment closeout, 2026-12-17).

What is known about a technology holds for the technologies that specialise
it, for the designs and references about it, and, for the part it plays, for
the technologies it is a component of, depends on or is kept working by. So
the knowledge of a record is its own, plus that of:

- the technology a design or reference realises (``realises``);
- the references about each technology reached (``described-by``): what a
  publication or design tool about a technology states is about that
  technology;
- each technology it specialises, to any depth (``specialises``);
- each technology it is composed of, to any depth, with their ancestors;
- each technology it, or one of the above, is enabled by, maintained with or
  manufactured with: one hop, with their ancestors.

An alternative's knowledge never applies. Rejected records and relations are
not followed. Each inherited item carries the record it was stated about, the
path to it (with each relation's evidence state and source), when it applies,
and its own source: an assessment's cited source, or the sources read by the
research job that stated a finding (findings do not cite per claim).

A component or a dependency passes on only what describes the part
wherever it is used: how it works, what it needs, its hazards, failure modes
and maintenance (presentation refinement 2026-12-18, section 2: a
relationship alone does not justify reproducing every associated finding).
Its research findings, review conclusions, performance, costs and
comparisons concern its own uses and stay with it, counted as withheld.

Never inherited, because they are a record's standing and not knowledge:
approval and other decisions, safety certification, physical validation and
field tests, evidence-maturity and bootstrap grades, and licences. Nor is a
figure without a cited source: an inherited assessment that states one must
be SUPPORTED by a source, and an inherited finding or failure mode that
states one is withheld. Withheld items are counted, not hidden silently.
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any

SPECIALISES = "specialises"
REALISES = "realises"
DESCRIBED_BY = "described-by"
REALISED_BY = "realised-by"
#: Relations followed onward: a component's own components apply too.
ONWARD = ("composed-of",)
#: Relations followed one hop: what a record depends on, is kept working by
#: or is made with. Their ancestors apply; their own relations do not.
ONE_HOP = ("enabled-by", "maintained-with", "manufactured-with")
MAX_DEPTH = 6

APPLIES = {
    REALISES: "about {to}, the technology {prev} realises",
    DESCRIBED_BY: "stated in {to}, a reference on {prev}",
    SPECIALISES: "general to every {to}; holds for {prev} unless a more specific record says "
                 "otherwise",
    "composed-of": "about the {to} in {prev}; applies where that component is used",
    "enabled-by": "about {to}, which {prev} depends on to work",
    "maintained-with": "about {to}, the practice that keeps {prev} working",
    "manufactured-with": "about {to}, one way {prev} is made",
    REALISED_BY: "about {to}, one technology that provides {prev}",
}

NOT_INHERITED = (
    "Never inherited: approval and other decisions, safety certification, physical "
    "validation and field tests, evidence-maturity and bootstrap grades, licences, and "
    "figures without a cited source.")

#: Assessment attributes that are a record's standing, not knowledge.
STANDING = re.compile(
    r"^(evidence|validation|bootstrap|field|licen[cs]|licensing|implementation|capability"
    r"|status|decision)|certif|approv|validat|maturity|safety_critical", re.I)
#: A figure with a unit, a percentage, a price or a pH: a quantitative claim.
QUANTITY = re.compile(
    r"[$€£]\s?\d|\bpH\s?[<>=≈~]?\s?\d|\d[\d.,]*\s?(%|percent\b|°\s?[CF]\b|[kMG]?Wh?\b|kWp\b|V\b"
    r"|Hz\b|rpm\b|bar\b|[kM]Pa\b|psi\b|mm\b|cm\b|km\b|m\b|m[23²³]|L\b|mL\b|ml\b|l/|litres?\b"
    r"|liters?\b|gal|kg\b|g\b|g/|mg\b|mg/|µg|ug/|ppm\b|ppb\b|CFU|cfu|MPN|ha\b|hectares?\b"
    r"|tonnes?\b|t/|lbs?\b|kN|N\b|Nm\b|h\b|hours?\b|days?\b|weeks?\b|months?\b|years?\b|min\b"
    r"|USD|EUR)")


#: Assessment attributes that describe a part wherever it is used.
PART_TOPICS = re.compile(r"^(description|mechanism|hazard|failure_mode|maintenance|requires"
                         r"|external_dependencies|safety|skills)", re.I)
PART_WITHHELD = "about the part's own uses (on its own record)"


def quantitative(value: Any) -> bool:
    return bool(QUANTITY.search(value if isinstance(value, str) else repr(value)))


def standing(attribute: str) -> bool:
    return bool(STANDING.search(attribute or ""))


def _clip(text: Any, size: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= size else text[: size - 1].rstrip() + "…"


_NODE = ("SELECT i.id, i.code, i.name, i.kind, i.status, i.parent_id, i.technology_id, "
         "i.capability_id, i.description, i.failure_modes, c.code AS capability "
         "FROM implementations i JOIN capabilities c ON c.id = i.capability_id ")


def _node(cur, cache: dict, nid: int) -> dict | None:
    if nid not in cache:
        cur.execute(_NODE + "WHERE i.id = %s", (nid,))
        cache[nid] = cur.fetchone()
    return cache[nid]


def _relations(cur, nid: int) -> list[dict]:
    cur.execute(
        "SELECT r.id, r.kind, r.route, r.related_id, r.state, r.locator, r.note, s.key AS source, "
        "s.title AS source_title, s.uri AS source_uri FROM technology_relations r "
        "LEFT JOIN graph_sources s ON s.id = r.source_id "
        "WHERE r.technology_id = %s AND r.status = 'active' AND r.kind = ANY(%s) "
        "ORDER BY r.kind, r.id", (nid, list(ONWARD + ONE_HOP)))
    return cur.fetchall()


def _references(cur, nid: int) -> list[int]:
    cur.execute("SELECT id FROM implementations WHERE technology_id = %s AND kind = 'reference' "
                "AND status <> 'rejected' ORDER BY id", (nid,))
    return [r["id"] for r in cur.fetchall()]


def lineage(cur, start: dict) -> list[dict]:
    """The live records whose knowledge applies to ``start`` (an
    implementation row as _NODE gives it), nearest first, each with the
    path to it."""
    cache = {start["id"]: start}
    seen = {start["id"]}
    queue = deque([(start, [], False)])
    out = []

    def push(nid, hop, path, one_hop):
        if nid in seen or len(path) >= MAX_DEPTH:
            return
        node = _node(cur, cache, nid)
        if node is None or node["status"] == "rejected":
            return
        seen.add(nid)
        hop = {**hop, "to": node["code"]}
        entry = (node, path + [hop], one_hop)
        out.append({"node": node, "path": entry[1]})
        queue.append(entry)

    while queue:
        node, path, one_hop = queue.popleft()
        here = {"from": node["code"]}
        if node["kind"] != "technology" and node["technology_id"]:
            push(node["technology_id"], {**here, "via": REALISES, "state": "record"}, path, False)
        if node["parent_id"]:
            push(node["parent_id"], {**here, "via": SPECIALISES, "state": "record"}, path, one_hop)
        if node["kind"] == "technology":
            for ref in _references(cur, node["id"]):
                push(ref, {**here, "via": DESCRIBED_BY, "state": "record"}, path, True)
        if one_hop or node["kind"] != "technology":
            continue
        for r in _relations(cur, node["id"]):
            push(r["related_id"], {**here, "via": r["kind"], "state": r["state"],
                                   "source": r["source"], "locator": r["locator"],
                                   "relation_id": r["id"],
                                   **({"route": r["route"]} if r["route"] else {})},
                 path, r["kind"] in ONE_HOP)
    return out


def _applies(path: list[dict], names: dict[str, str]) -> str:
    hop = path[-1]
    text = APPLIES[hop["via"]].format(prev=names.get(hop["from"], hop["from"]),
                                      to=names.get(hop["to"], hop["to"]))
    routed = [h for h in path if h.get("route")]
    if routed:
        text += "; only on the " + ", ".join(
            f"{h['route']} route of {names.get(h['from'], h['from'])}" for h in routed)
    inferred = [h for h in path if h["state"] not in ("record", "SUPPORTED")]
    if inferred:
        text += "; the relation " + ", ".join(
            f"{h['from']} {h['via']} {h['to']}" for h in inferred) + " is not sourced"
    return text


def path_text(path: list[dict]) -> str:
    return " ".join([path[0]["from"]] + [f"-{h['via']}{_route(h)}-> {h['to']}" for h in path])


def _route(hop: dict) -> str:
    return f"[{hop['route']}]" if hop.get("route") else ""


def _finding_sources(cur, job_ids: list[int], per_job: int = 4) -> dict[int, list[dict]]:
    """The sources each research job read (evidence rows name their jobs)."""
    if not job_ids:
        return {}
    keys = [str(j) for j in job_ids]
    cur.execute(
        "SELECT (e.metadata->>'job_id')::bigint AS job_id, e.id, e.source_uri, e.title "
        "FROM evidence e WHERE e.metadata->>'job_id' = ANY(%s) AND e.source_uri IS NOT NULL "
        "UNION ALL SELECT (x->>'job_id')::bigint, e.id, e.source_uri, e.title FROM evidence e, "
        "jsonb_array_elements(CASE WHEN jsonb_typeof(e.metadata->'jobs') = 'array' "
        "THEN e.metadata->'jobs' ELSE '[]'::jsonb END) x "
        "WHERE x->>'job_id' = ANY(%s) AND e.source_uri IS NOT NULL ORDER BY 1, 2",
        (keys, keys))
    out: dict[int, list[dict]] = {}
    for r in cur.fetchall():
        got = out.setdefault(r["job_id"], [])
        if len(got) < per_job:
            got.append({"uri": r["source_uri"], "title": _clip(r["title"], 160)})
    return out


def _verification(v: dict) -> dict:
    """What a finding's verification says, as research and packs are shown it."""
    return {k: v.get(k) for k in ("status", "source_url", "locator", "limitations", "reviewer",
                                  "verified_at") if v.get(k)}


def _findings(cur, column: str, ids: list[int], size: int) -> dict[int, list[dict]]:
    if not ids:
        return {}
    cur.execute(
        f"SELECT id, {column} AS node, finding, confidence, status, job_id, verification FROM findings "
        f"WHERE {column} = ANY(%s) AND status <> 'superseded' "
        "ORDER BY confidence DESC NULLS LAST, id", (ids,))
    rows = cur.fetchall()
    sources = _finding_sources(cur, sorted({r["job_id"] for r in rows if r["job_id"]}))
    out: dict[int, list[dict]] = {}
    for r in rows:
        out.setdefault(r["node"], []).append({
            "id": r["id"], "finding": _clip(r["finding"], size), "confidence": r["confidence"],
            **({"status": r["status"]} if r["status"] == "disputed" else {}),
            "job_id": r["job_id"], "sources_read": sources.get(r["job_id"], []),
            **({"verification": _verification(r["verification"])} if r["verification"] else {}),
            "quantitative": quantitative(r["finding"])})
    return out


def _assessments(cur, subject_type: str, ids: list[int]) -> dict[int, list[dict]]:
    if not ids:
        return {}
    cur.execute(
        "SELECT a.id, a.subject_id AS node, a.attribute, a.value, a.state, a.locator, "
        "a.excerpt, a.basis, s.key, s.title, s.uri FROM graph_assessments a "
        "LEFT JOIN graph_sources s ON s.id = a.source_id "
        "WHERE a.subject_type = %s AND a.subject_id = ANY(%s) ORDER BY a.attribute, a.id",
        (subject_type, ids))
    out: dict[int, list[dict]] = {}
    for r in cur.fetchall():
        out.setdefault(r["node"], []).append({
            "id": r["id"], "attribute": r["attribute"], "value": r["value"], "state": r["state"],
            "source": ({"key": r["key"], "title": r["title"], "uri": r["uri"]}
                       if r["key"] else None),
            "locator": r["locator"], "basis": _clip(r["basis"] or r["excerpt"], 300)})
    return out


def _conclusions(cur, ids: list[int]) -> dict[int, list[dict]]:
    """The latest project-review conclusions of the projects each record
    stands for (project_subject)."""
    if not ids:
        return {}
    cur.execute(
        "SELECT * FROM (SELECT DISTINCT ON (j.project_id) project_subject(j.project_id) AS node, "
        "p.code AS project, j.id AS job_id, j.output->'review'->'knowledge' AS knowledge "
        "FROM jobs j JOIN projects p ON p.id = j.project_id "
        "WHERE j.job_type = 'project-review' AND j.status = 'completed' "
        "AND jsonb_typeof(j.output->'review'->'knowledge') = 'object' "
        "ORDER BY j.project_id, j.completed_at DESC) k WHERE k.node = ANY(%s)", (ids,))
    out: dict[int, list[dict]] = {}
    for r in cur.fetchall():
        out.setdefault(r["node"], []).append(
            {"project": r["project"], "job_id": r["job_id"], "knowledge": r["knowledge"]})
    return out


class _Withheld(dict):
    def add(self, reason: str) -> None:
        self[reason] = self.get(reason, 0) + 1


def _inheritable(items: dict, withheld: _Withheld) -> dict:
    """An inherited record's items, less what never passes between records."""
    findings = []
    for f in items["findings"]:
        if f["quantitative"]:
            withheld.add("figure without a cited source")
        else:
            findings.append(f)
    assessments = []
    for a in items["assessments"]:
        if a["state"] == "UNKNOWN":
            withheld.add("unknown")
        elif standing(a["attribute"]):
            withheld.add("standing (approval, certification, validation, grade, licence)")
        elif quantitative(a["value"]) and not (a["state"] == "SUPPORTED" and a["source"]):
            withheld.add("figure without a cited source")
        else:
            assessments.append(a)
    failure_modes = []
    for m in items["failure_modes"]:
        if quantitative(m):
            withheld.add("figure without a cited source")
        else:
            failure_modes.append(m)
    conclusions = []
    for c in items["conclusions"]:
        for text in (c["knowledge"] or {}).get("conclusions") or []:
            if not isinstance(text, str) or not text.strip():
                continue
            if quantitative(text):
                withheld.add("figure without a cited source")
            else:
                conclusions.append({"project": c["project"], "job_id": c["job_id"],
                                    "conclusion": _clip(text, 400)})
    return {"findings": findings, "assessments": assessments,
            "failure_modes": failure_modes, "conclusions": conclusions}


def _as_part(items: dict, withheld: _Withheld) -> dict:
    """What a component or dependency passes on: what describes the part."""
    for _ in items["findings"] + items["conclusions"]:
        withheld.add(PART_WITHHELD)
    assessments = []
    for a in items["assessments"]:
        if PART_TOPICS.search(a["attribute"] or ""):
            assessments.append(a)
        else:
            withheld.add(PART_WITHHELD)
    return {"findings": [], "assessments": assessments,
            "failure_modes": items["failure_modes"], "conclusions": []}


def _part_path(path: list[dict]) -> bool:
    return any(h["via"] in ONWARD + ONE_HOP for h in path)


def _own(items: dict) -> dict:
    return {"findings": items["findings"],
            "assessments": [a for a in items["assessments"]
                            if a["state"] != "UNKNOWN" and not standing(a["attribute"])],
            "failure_modes": items["failure_modes"],
            "conclusions": items["conclusions"]}


def _items(cur, subject_type: str, rows: list[dict], size: int) -> dict[int, dict]:
    ids = [r["id"] for r in rows]
    column = ("subject_capability_id" if subject_type == "capability"
              else "subject_implementation_id")
    findings = _findings(cur, column, ids, size)
    assessments = _assessments(cur, subject_type, ids)
    conclusions = _conclusions(cur, ids) if subject_type == "implementation" else {}
    return {r["id"]: {"findings": findings.get(r["id"], []),
                      "assessments": assessments.get(r["id"], []),
                      "failure_modes": [_clip(m, 300) for m in (r.get("failure_modes") or [])
                                        if isinstance(m, str) and m.strip()][:20],
                      "conclusions": conclusions.get(r["id"], [])}
            for r in rows}


def _empty(items: dict) -> bool:
    return not any(items[k] for k in ("findings", "assessments", "failure_modes", "conclusions"))


def of_implementation(cur, row: dict, size: int = 600) -> dict[str, Any]:
    """The knowledge of a technology, design or reference (a _NODE row)."""
    reached = lineage(cur, row)
    nodes = [row] + [r["node"] for r in reached]
    items = _items(cur, "implementation", nodes, size)
    names = {n["code"]: n["name"] for n in nodes}
    withheld = _Withheld()
    inherited = []
    for r in reached:
        node = r["node"]
        got = _inheritable(items[node["id"]], withheld)
        if _part_path(r["path"]):
            got = _as_part(got, withheld)
        inherited.append({
            "from": {"code": node["code"], "name": node["name"], "kind": node["kind"],
                     "status": node["status"], "capability": node["capability"]},
            "path": r["path"], "path_text": path_text(r["path"]),
            "applies": _applies(r["path"], names), **got})
    technology = parent = None
    for r in reached:
        if r["path"][-1]["via"] == REALISES and len(r["path"]) == 1:
            technology = r["node"]["code"]
        if r["path"][-1]["via"] == SPECIALISES and len(r["path"]) == 1:
            parent = r["node"]["code"]
    return {
        "subject": {"type": "implementation", "code": row["code"], "name": row["name"],
                    "kind": row["kind"], "status": row["status"],
                    "capability": row["capability"], "technology": technology,
                    "parent": parent},
        "own": _own(items[row["id"]]),
        "inherited": inherited,
        "withheld": dict(withheld),
        "rule": NOT_INHERITED,
    }


def of_capability(cur, row: dict, size: int = 600) -> dict[str, Any]:
    """The knowledge of a capability: its own, and that of the technologies
    that provide it (one hop down, with their own knowledge only)."""
    own = _items(cur, "capability", [row], size)[row["id"]]
    cur.execute(_NODE + "WHERE i.capability_id = %s AND i.kind = 'technology' "
                "AND i.status <> 'rejected' ORDER BY i.status = 'approved' DESC, i.code",
                (row["id"],))
    techs = cur.fetchall()
    items = _items(cur, "implementation", techs, size)
    withheld = _Withheld()
    provided = []
    for t in techs:
        path = [{"from": row["code"], "via": REALISED_BY, "to": t["code"], "state": "record"}]
        provided.append({
            "from": {"code": t["code"], "name": t["name"], "kind": t["kind"],
                     "status": t["status"], "capability": t["capability"]},
            "path": path, "path_text": path_text(path),
            "applies": _applies(path, {row["code"]: row["name"], t["code"]: t["name"]}),
            **_inheritable(items[t["id"]], withheld)})
    return {
        "subject": {"type": "capability", "code": row["code"], "name": row["name"],
                    "status": row["status"]},
        "own": _own(own),
        "inherited": provided,
        "withheld": dict(withheld),
        "rule": NOT_INHERITED,
    }


def implementation_row(cur, code: str | None = None, nid: int | None = None) -> dict | None:
    if code is not None:
        cur.execute(_NODE + "WHERE i.code = %s", (code,))
    else:
        cur.execute(_NODE + "WHERE i.id = %s", (nid,))
    return cur.fetchone()


def capability_row(cur, code: str | None = None, cid: int | None = None) -> dict | None:
    cur.execute("SELECT id, code, name, status, failure_modes FROM capabilities WHERE "
                + ("code = %s" if code is not None else "id = %s"),
                (code if code is not None else cid,))
    return cur.fetchone()


def of_subject(cur, capability_id: int | None = None, implementation_id: int | None = None,
               size: int = 600) -> dict | None:
    if implementation_id:
        row = implementation_row(cur, nid=implementation_id)
        return of_implementation(cur, row, size) if row else None
    if capability_id:
        row = capability_row(cur, cid=capability_id)
        return of_capability(cur, row, size) if row else None
    return None


def for_job(k: dict, own_limit: int = 80, inherited_limit: int = 40,
            inherited_only: bool = False) -> dict[str, Any]:
    """A job's compact 'known': the subject's own findings (with ids, so a
    worker can revise one) and assessments, and what it inherits, nearest
    first, with each item's path, applicability and sources."""
    def finding(f, size):
        return {"id": f["id"], "finding": _clip(f["finding"], size),
                "confidence": f["confidence"],
                **({"status": f["status"]} if f.get("status") else {}),
                **({"verification": f["verification"]} if f.get("verification") else {}),
                "sources_read": [s["uri"] for s in f["sources_read"]]}

    def assessment(a):
        return {"attribute": a["attribute"], "value": a["value"], "state": a["state"],
                "source": (a["source"] or {}).get("uri") or (a["source"] or {}).get("key"),
                "locator": a["locator"]}

    out: dict[str, Any] = {"subject": k["subject"]}
    if not inherited_only:
        out["findings"] = [finding(f, 600) for f in k["own"]["findings"][:own_limit]]
        out["assessments"] = [assessment(a) for a in k["own"]["assessments"][:40]]
    budget = inherited_limit
    inherited = []
    for r in k["inherited"]:
        if _empty(r):
            continue
        take = r["findings"][:max(budget, 0)]
        budget -= len(take)
        inherited.append({
            "from": r["from"]["code"], "name": r["from"]["name"], "path": r["path_text"],
            "applies": r["applies"],
            "findings": [finding(f, 400) for f in take],
            "assessments": [assessment(a) for a in r["assessments"][:15]],
            "failure_modes": r["failure_modes"][:10],
            "conclusions": [c["conclusion"] for c in r["conclusions"][:6]]})
    out["inherited"] = inherited
    out["withheld"] = k["withheld"]
    out["rule"] = k["rule"]
    return out


def finding_ids(known: dict) -> set[int]:
    """The ids of the findings a job was shown (own and inherited)."""
    ids = {f["id"] for f in known.get("findings") or [] if isinstance(f, dict) and "id" in f}
    for key in ("related_findings",):  # jobs queued before the closeout
        ids |= {f["id"] for f in known.get(key) or [] if isinstance(f, dict) and "id" in f}
    for r in known.get("inherited") or []:
        if isinstance(r, dict):
            ids |= {f["id"] for f in r.get("findings") or [] if isinstance(f, dict) and "id" in f}
    return ids


CONTEXT = (
    " 'related_knowledge' is what Applied Commons holds about the records this one "
    "realises, specialises, contains or depends on, each with its path, when it applies "
    "and the sources its research read. It is context, not evidence, and not an "
    "independent check: confirm anything you rely on. Use it to find hazards and failure "
    "modes the record misses.")


def with_context(payload: dict, k: dict) -> dict:
    """A review job's input with the related knowledge (instructions added once)."""
    payload = dict(payload)
    payload["related_knowledge"] = for_job(k, inherited_only=True)
    text = payload.get("instructions") or ""
    if "'related_knowledge' is what Applied Commons holds" not in text:
        payload["instructions"] = text + CONTEXT
    return payload


def trim(k: dict, own: int = 8, each: int = 4) -> dict:
    """A record's knowledge for a page: the first items of each list, with
    the totals."""
    def cut(items: dict, n: int) -> dict:
        out = {}
        for key in ("findings", "assessments", "failure_modes", "conclusions"):
            values = items.get(key) or []
            out[key] = values[:n]
            out[f"{key}_total"] = len(values)
        return out
    return {**k, "own": cut(k["own"], own),
            "inherited": [{**r, **cut(r, each)} for r in k["inherited"] if not _empty(r)]}
