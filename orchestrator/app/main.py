import hmac
import json
import os
import re
import time
from datetime import datetime
from typing import Any

import articles
import audit
import graph
import knowledge
import library
import modular
import packs
import pathways
import research

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, model_validator


DATABASE_URL = os.environ["DATABASE_URL"]

# The maintainer's authority (database architecture correction, section 6):
# a decision, a steer or a graph update posted as the maintainer carries this
# token in MAINTAINER_HEADER. The file is mounted read-only from the host,
# where the maintainer's accounts can read it and autonomous workers cannot.
# Without a token file every maintainer action is refused.
MAINTAINER_TOKEN_FILE_ENV = "AC_MAINTAINER_TOKEN_FILE"
MAINTAINER_TOKEN_FILE = "/run/secrets/ac-maintainer-token"
MAINTAINER_HEADER = "X-AC-Maintainer"


def _maintainer_token() -> str | None:
    path = os.environ.get(MAINTAINER_TOKEN_FILE_ENV, MAINTAINER_TOKEN_FILE)
    try:
        with open(path, encoding="utf-8") as fh:
            token = fh.read().strip()
    except OSError:
        return None
    return token if len(token) >= 32 else None


def is_maintainer(request: Request) -> bool:
    token = _maintainer_token()
    given = request.headers.get(MAINTAINER_HEADER, "")
    return token is not None and hmac.compare_digest(given.encode(), token.encode())


def require_maintainer(request: Request) -> None:
    """Refuse a maintainer action that does not carry the maintainer token."""
    if _maintainer_token() is None:
        raise HTTPException(status_code=503,
                            detail="maintainer actions are closed: no maintainer token on the server")
    if not is_maintainer(request):
        raise HTTPException(status_code=403,
                            detail=f"a maintainer action: send the maintainer token in {MAINTAINER_HEADER}")


MAINTAINER = [Depends(require_maintainer)]

# Job types reserved for one claiming worker. Apollo executes AC research
# classes through Hermes; reserving them means no other worker (such as
# the NUC worker) can claim them, even after a lease expires. Override with
# JOB_TYPE_OWNERS="type=worker,type=worker" (an empty value disables it).
DEFAULT_JOB_TYPE_OWNERS = {
    "need-brief": "apollo-hermes",
    "candidate-discovery": "apollo-hermes",
    "project-review": "apollo-hermes",
    "build-pack": "apollo-hermes",
    "standards-synthesis": "apollo-hermes",
    "standard-verification": "apollo-hermes",
    "module-synthesis": "apollo-hermes",
    "system-design": "apollo-hermes",
    "roadmap-revision": "apollo-hermes",
    "project-relations": "apollo-hermes",
    "need-progress": "apollo-hermes",
    "standards-review": "apollo-hermes",
    "safety-review": "apollo-hermes",
    "catalogue-audit": "apollo-hermes",
    "graph-review": "apollo-hermes",
    "candidate-assessment": "apollo-hermes",
    "literature-collection": "apollo-hermes",
    "source-summarisation": "apollo-hermes",
    "evidence-extraction": "apollo-hermes",
}


def job_type_owners() -> dict[str, str]:
    raw = os.environ.get("JOB_TYPE_OWNERS")
    if raw is None:
        return dict(DEFAULT_JOB_TYPE_OWNERS)
    owners = {}
    for pair in filter(None, (p.strip() for p in raw.split(","))):
        job_type, _, worker = pair.partition("=")
        if not job_type or not worker:
            raise RuntimeError(f"invalid JOB_TYPE_OWNERS entry: {pair!r}")
        owners[job_type.strip()] = worker.strip()
    return owners


QUESTION_STATUSES = ("candidate", "open", "answered", "parked")

app = FastAPI(
    title="Applied Commons Orchestrator",
    version="0.1.0",
)


def db():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
    )


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class QuestionCreate(BaseModel):
    #: The project, when the question belongs to one. Research on a
    #: capability or technology needs none: it names its subject.
    project_id: int | None = None
    question: str
    parent_question_id: int | None = None
    priority: float | None = None
    #: The technical subject, by code, when it is not the project's own
    #: graph record (migration 035): a capability, or a technology or design.
    subject_capability: str | None = None
    subject_implementation: str | None = None

    @model_validator(mode="after")
    def _one_subject(self):
        if self.subject_capability and self.subject_implementation:
            raise ValueError("name one subject: a capability or an implementation")
        if self.project_id is None and not (self.subject_capability or self.subject_implementation
                                            or self.parent_question_id):
            raise ValueError("a question without a project names its subject")
        return self


class JobCreate(BaseModel):
    project_id: int
    question_id: int | None = None
    job_type: str
    worker: str = "unassigned"
    priority: float = Field(default=0.5, ge=0.0, le=1.0)
    input: dict[str, Any] = Field(default_factory=dict)


class JobClaim(BaseModel):
    worker: str
    job_types: list[str]
    #: This job only, if it is claimable by this worker (one of job_types,
    #: queued for it or unassigned, or its lease lapsed); otherwise nothing.
    job_id: int | None = None


class FindingIn(BaseModel):
    finding: str = Field(min_length=1, max_length=4000)
    confidence: float = Field(ge=0.0, le=1.0)


class EvidenceIn(BaseModel):
    source_uri: str = Field(pattern=r"^https?://", max_length=2000)
    title: str | None = Field(default=None, max_length=500)
    source_type: str | None = Field(default=None, max_length=100)


def _store_evidence(cur, project_id, e: "EvidenceIn", job_id, worker) -> None:
    """One row per project and source: a later job that reads the same
    source again is added to the row's `jobs`, not stored as a new row."""
    seen = {"job_id": job_id, "worker": worker}
    cur.execute(
        "SELECT id, metadata FROM evidence WHERE project_id IS NOT DISTINCT FROM %s "
        "AND source_uri = %s ORDER BY id LIMIT 1 FOR UPDATE",
        (project_id, e.source_uri))
    row = cur.fetchone()
    if row is None:
        cur.execute(
            "INSERT INTO evidence (project_id, source_uri, title, source_type, metadata) "
            "VALUES (%s, %s, %s, %s, %s)",
            (project_id, e.source_uri, e.title, e.source_type, Jsonb(seen)))
        return
    meta = row["metadata"] or {}
    jobs = meta.get("jobs") or []
    if meta.get("job_id") != job_id and all(j.get("job_id") != job_id for j in jobs):
        meta = {**meta, "jobs": [*jobs, seen]}
    cur.execute(
        "UPDATE evidence SET title = COALESCE(title, %s), "
        "source_type = COALESCE(source_type, %s), metadata = %s WHERE id = %s",
        (e.title, e.source_type, Jsonb(meta), row["id"]))


class JobComplete(BaseModel):
    worker: str
    output: dict[str, Any] = Field(default_factory=dict)


class JobFail(BaseModel):
    worker: str
    error: str


class JobHeartbeat(BaseModel):
    worker: str


class QuestionStatus(BaseModel):
    status: str


class ProjectCreate(BaseModel):
    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    maslow_level: int = Field(ge=1, le=5)
    domain: str = Field(min_length=1, max_length=100)
    status: str = Field(default="candidate", pattern="^(candidate|active|paused|parked|completed)$")


class ProjectStatus(BaseModel):
    status: str = Field(pattern="^(candidate|active|paused|parked|completed)$")


class BacklogDiscover(BaseModel):
    limit: int = Field(default=20, ge=1, le=200)


class ProjectSteer(BaseModel):
    steer: str | None = Field(default=None, pattern="^(build|park|release)$")
    note: str = Field(default="", max_length=2000)


class ProjectPriority(BaseModel):
    priority: bool
    note: str = Field(default="", max_length=2000)


class Suggestion(research.Candidate):
    """A project the maintainer names for a category (policy section 4d)."""
    category_id: int
    priority: bool = True
    note: str = Field(default="", max_length=2000)


class FocusedDiscovery(BaseModel):
    """A discovery the maintainer asks for in a category (section 4d);
    with ``pick``, its best assessed candidate becomes a priority."""
    focus: str = Field(min_length=3, max_length=500)
    note: str = Field(default="", max_length=2000)
    pick: bool = True


class ProjectMerge(BaseModel):
    """Merge a duplicate into the project that replaces it (section 4d);
    ``category_id`` optionally moves the survivor to a better-fitting
    primary category."""
    into: int
    category_id: int | None = None
    note: str = Field(default="", max_length=2000)


class Solved(BaseModel):
    """The maintainer's judgement that a need is substantially solved."""
    solved: bool
    note: str = Field(default="", max_length=2000)


class Decision(BaseModel):
    """The maintainer's decision on a standard or a roadmap version."""
    decision: str = Field(pattern="^(approved|rejected|proposed)$")
    note: str = Field(default="", max_length=2000)


class StandardProposal(modular.StandardIn):
    """A standard the maintainer proposes; ``supersedes`` names an approved
    standard it would replace once approved."""
    supersedes: str | None = None
    note: str = Field(default="", max_length=2000)


class MaintainerVerification(BaseModel):
    """A verification the maintainer supplies instead of waiting for a
    standard-verification job; ``spec_hash`` is the spec it checked."""
    verification: modular.Verification
    verified_by: str = Field(min_length=3, max_length=200)
    spec_hash: str = Field(min_length=16, max_length=16)


class StandardRevision(BaseModel):
    """The maintainer's revision of a proposed standard; fields left out
    keep their value."""
    spec: str = Field(min_length=10, max_length=3000)
    name: str | None = Field(default=None, min_length=3, max_length=160)
    rationale: str | None = Field(default=None, min_length=10, max_length=2000)
    used_by: list[str] | None = Field(default=None, max_length=20)
    note: str = Field(default="", max_length=2000)


class SiteIn(BaseModel):
    code: str = Field(pattern="^[a-z0-9-]{2,40}$")
    profile: dict[str, Any]


class ArchiveRecord(BaseModel):
    project_id: int
    source_uri: str = Field(pattern=r"^https://", max_length=2000)
    kind: str = Field(pattern="^(git|file)$")
    revision: str = Field(default="", max_length=64)
    resolved_revision: str | None = Field(default=None, max_length=64)
    licence: str = Field(default="unknown", max_length=200)
    status: str = Field(pattern="^(archived|skipped|failed)$")
    path: str | None = Field(default=None, max_length=1000)
    bytes: int | None = Field(default=None, ge=0)
    sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    note: str = Field(default="", max_length=2000)


class PreservationRecord(BaseModel):
    """A public archive's copy of a design source (section 4c)."""
    source_uri: str = Field(pattern=r"^https://", max_length=2000)
    service: str = Field(pattern="^(software-heritage|wayback)$")
    status: str = Field(pattern="^(held|requested|failed)$")
    reference: str | None = Field(default=None, max_length=2000)
    captured_at: datetime | None = None
    note: str = Field(default="", max_length=2000)


class LinkCheck(BaseModel):
    url: str = Field(max_length=2000)
    state: str = Field(pattern="^(ok|broken|blocked|unreachable|skipped)$")
    status: int | None = None
    final_url: str | None = Field(default=None, max_length=2000)
    note: str = Field(default="", max_length=300)


class SourceCheck(BaseModel):
    """One check of a project's sources (ops/checks/check_sources.py)."""
    links: list[LinkCheck] = Field(default_factory=list, max_length=40)
    licence: str | None = Field(default=None, max_length=200)
    licence_class: str = Field(
        pattern="^(open|share-alike|non-commercial|restricted|none|unknown)$")
    licence_source: str | None = Field(default=None, max_length=200)
    repository: str | None = Field(default=None, max_length=2000)
    last_activity: datetime | None = None
    archived: bool | None = None


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()

    return {
        "status": "ok",
        "database": "ok",
    }


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

@app.get("/projects")
def get_projects():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    code,
                    name,
                    maslow_level,
                    domain,
                    status,
                    created_at
                FROM projects
                ORDER BY id;
                """
            )

            return cur.fetchall()


@app.post("/projects")
def create_project(item: ProjectCreate):
    """Record a project. New projects are candidates: making one active
    (and so eligible for backlog discovery) is an explicit status change."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO projects (code, name, maslow_level, domain, status)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, code, name, maslow_level, domain, status, created_at;
                """,
                (item.code, item.name, item.maslow_level, item.domain, item.status),
            )
            result = cur.fetchone()
        conn.commit()
    return result


@app.post("/projects/{project_id}/status", dependencies=MAINTAINER)
def set_project_status(project_id: int, item: ProjectStatus):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE projects SET status = %s WHERE id = %s
                RETURNING id, code, name, maslow_level, domain, status;
                """,
                (item.status, project_id),
            )
            result = cur.fetchone()
        conn.commit()
    if result is None:
        raise HTTPException(status_code=404, detail="no such project")
    return result


@app.post("/projects/{project_id}/steer", dependencies=MAINTAINER)
def steer_project(project_id: int, item: ProjectSteer):
    """Maintainer override (policy section 4d): 'build' forces a build
    pack, 'park' parks the project; null clears the steer without undoing
    what it caused. The next pipeline step acts on it."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE projects SET steer = %s, steer_note = %s, steered_at = NOW()
                WHERE id = %s
                RETURNING id, code, name, status, steer, steer_note, steered_at;
                """,
                (item.steer, item.note or None, project_id),
            )
            result = cur.fetchone()
        conn.commit()
    if result is None:
        raise HTTPException(status_code=404, detail="no such project")
    return result


@app.post("/projects/{project_id}/priority", dependencies=MAINTAINER)
def prioritise_project(project_id: int, item: ProjectPriority):
    """Maintainer priority (policy section 4d): a priority project is
    admitted once assessed, outside the slot limit, and its jobs are claimed
    first. Clearing it does not undo an admission."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE projects SET priority = %s, priority_note = %s,
                       prioritised_at = CASE WHEN %s THEN NOW() ELSE prioritised_at END
                WHERE id = %s
                RETURNING id, code, name, status, priority, priority_note, prioritised_at;
                """,
                (item.priority, item.note or None, item.priority, project_id),
            )
            result = cur.fetchone()
        conn.commit()
    if result is None:
        raise HTTPException(status_code=404, detail="no such project")
    return result


@app.post("/projects/suggest")
def suggest_project(item: Suggestion):
    """A project the maintainer names (policy section 4d). It enters as a
    candidate and is assessed like a discovered one; a project already in
    the category under that name is returned (and prioritised if asked)
    instead of being added twice."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT layer, name FROM need_categories WHERE id = %s",
                        (item.category_id,))
            category = cur.fetchone()
            if category is None:
                raise HTTPException(status_code=404, detail="no such category")
            cur.execute(
                """
                INSERT INTO projects (code, name, maslow_level, domain, status, category_id,
                                      summary, source_uris, priority, priority_note,
                                      prioritised_at)
                VALUES (%s, %s, %s, %s, 'candidate', %s, %s, %s, %s, %s,
                        CASE WHEN %s THEN NOW() END)
                ON CONFLICT DO NOTHING
                RETURNING id, code, name, status, priority;
                """,
                (f"c{item.category_id}-{research.slug(item.name)}", item.name,
                 category["layer"], category["name"], item.category_id, item.summary,
                 Jsonb(item.source_uris), item.priority, item.note or None, item.priority),
            )
            result = cur.fetchone()
            added = result is not None
            if not added:
                cur.execute(
                    "SELECT id, code, name, status, priority FROM projects "
                    "WHERE (category_id = %s AND lower(name) = lower(%s)) OR code = %s",
                    (item.category_id, item.name,
                     f"c{item.category_id}-{research.slug(item.name)}"))
                result = cur.fetchone()
                if result and item.priority and not result["priority"]:
                    cur.execute(
                        "UPDATE projects SET priority = TRUE, priority_note = %s, "
                        "prioritised_at = NOW() WHERE id = %s",
                        (item.note or None, result["id"]))
                    result["priority"] = True
        conn.commit()
    return {**result, "added": added}


#: A project listed under a category: its own, or one it was also listed
#: under (project_categories). Format with the project alias and the
#: category placeholder or column.
IN_CATEGORY = ("({p}.category_id = {c} OR EXISTS (SELECT 1 FROM project_categories pc "
               "WHERE pc.project_id = {p}.id AND pc.category_id = {c}))")


def _also_list(cur, project_id, category_id, reason) -> None:
    """List a project under another category too (not its own)."""
    cur.execute(
        "INSERT INTO project_categories (project_id, category_id, reason) "
        "SELECT %s, %s, %s WHERE NOT EXISTS (SELECT 1 FROM projects "
        "WHERE id = %s AND category_id = %s) ON CONFLICT DO NOTHING",
        (project_id, category_id, reason[:2000], project_id, category_id))


@app.post("/projects/{project_id}/merge", dependencies=MAINTAINER)
def merge_project(project_id: int, item: ProjectMerge):
    """Merge a duplicate project into the one that replaces it (policy
    section 4d). The duplicate keeps its records, with status 'merged';
    the survivor is listed under the duplicate's categories too, gains its
    sources, relations, priority and the more basic of their layers, and
    the duplicate's queued jobs are stopped."""
    if item.into == project_id:
        raise HTTPException(status_code=422, detail="a project cannot be merged into itself")
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM projects WHERE id = ANY(%s) FOR UPDATE",
                        ([project_id, item.into],))
            rows = {r["id"]: r for r in cur.fetchall()}
            dup, keep = rows.get(project_id), rows.get(item.into)
            if dup is None or keep is None:
                raise HTTPException(status_code=404, detail="no such project")
            if dup["merged_into"] or keep["merged_into"]:
                raise HTTPException(status_code=409, detail="already merged")
            reason = f"merged from #{dup['id']} {dup['name']}"
            if item.category_id is not None and item.category_id != keep["category_id"]:
                cur.execute("SELECT id, layer, name FROM need_categories WHERE id = %s",
                            (item.category_id,))
                category = cur.fetchone()
                if category is None:
                    raise HTTPException(status_code=404, detail="no such category")
                earlier = keep["category_id"]
                cur.execute("DELETE FROM project_categories WHERE project_id = %s "
                            "AND category_id = %s", (keep["id"], category["id"]))
                cur.execute("UPDATE projects SET category_id = %s, domain = %s, "
                            "maslow_level = LEAST(maslow_level, COALESCE(%s, maslow_level)) "
                            "WHERE id = %s",
                            (category["id"], category["name"], category["layer"], keep["id"]))
                keep["category_id"] = category["id"]
                if earlier:
                    _also_list(cur, keep["id"], earlier, "its earlier primary category")
            if dup["category_id"]:
                _also_list(cur, keep["id"], dup["category_id"], reason)
            cur.execute("SELECT category_id FROM project_categories WHERE project_id = %s",
                        (dup["id"],))
            for row in cur.fetchall():
                _also_list(cur, keep["id"], row["category_id"], reason)
            sources = list(dict.fromkeys(list(keep["source_uris"] or [])
                                         + list(dup["source_uris"] or [])))
            serves = list(dict.fromkeys(list(keep["serves"] or []) + list(dup["serves"] or [])))
            cur.execute(
                "UPDATE projects SET source_uris = %s, serves = %s, "
                "maslow_level = LEAST(maslow_level, %s), "
                "priority = priority OR %s, "
                "prioritised_at = COALESCE(prioritised_at, %s) WHERE id = %s",
                (Jsonb(sources), Jsonb(serves) if serves or keep["serves"] is not None else None,
                 dup["maslow_level"], dup["priority"], dup["prioritised_at"], keep["id"]))
            cur.execute("UPDATE projects SET merged_into = %s WHERE merged_into = %s",
                        (keep["id"], dup["id"]))
            # Relations move to the survivor, minus any it now has with itself
            # or already holds.
            cur.execute("DELETE FROM project_relations r WHERE (r.a = %(d)s AND r.b = %(k)s) "
                        "OR (r.a = %(k)s AND r.b = %(d)s)", {"d": dup["id"], "k": keep["id"]})
            for col, other in (("a", "b"), ("b", "a")):
                cur.execute(
                    f"DELETE FROM project_relations r WHERE r.{col} = %(d)s AND EXISTS ("
                    f"SELECT 1 FROM project_relations s WHERE s.{col} = %(k)s "
                    f"AND s.{other} = r.{other} AND s.kind = r.kind)",
                    {"d": dup["id"], "k": keep["id"]})
                cur.execute(f"UPDATE project_relations SET {col} = %s WHERE {col} = %s",
                            (keep["id"], dup["id"]))
            cur.execute(
                "UPDATE jobs SET status = 'failed', error = %s, completed_at = NOW(), "
                "lease_until = NULL WHERE project_id = %s AND status = 'queued' "
                "RETURNING id",
                (f"project merged into #{keep['id']}", dup["id"]))
            stopped = [r["id"] for r in cur.fetchall()]
            # Unanswered questions without findings go to the survivor: open
            # if it is being researched, else candidates until it is admitted.
            cur.execute(
                "UPDATE questions q SET project_id = %s, status = CASE WHEN %s = 'active' "
                "THEN 'open' ELSE 'candidate' END WHERE q.project_id = %s "
                "AND q.status IN ('candidate', 'open') "
                "AND NOT EXISTS (SELECT 1 FROM findings f WHERE f.question_id = q.id) "
                "RETURNING q.id", (keep["id"], keep["status"], dup["id"]))
            moved = [r["id"] for r in cur.fetchall()]
            cur.execute("UPDATE projects SET status = 'merged', merged_into = %s, "
                        "merged_at = NOW(), priority = FALSE WHERE id = %s",
                        (keep["id"], dup["id"]))
            _decide(cur, dup["id"], "merge",
                    f"merged into #{keep['id']} {keep['name']}"
                    + (f" ({item.note})" if item.note else "")
                    + (f"; questions {', '.join(map(str, moved))} moved to it" if moved else ""),
                    research.MERGE_AUTHOR)
        conn.commit()
    return {"id": dup["id"], "merged_into": keep["id"], "stopped_jobs": stopped,
            "moved_questions": moved}


# ---------------------------------------------------------------------------
# Questions
# ---------------------------------------------------------------------------

@app.get("/questions")
def get_questions():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    project_id,
                    parent_question_id,
                    question,
                    status,
                    priority,
                    subject_capability_id,
                    subject_implementation_id,
                    subject_unresolved,
                    created_at
                FROM questions
                ORDER BY id;
                """
            )

            return cur.fetchall()


def _has_subject(cur, project_id, question_id=None) -> bool:
    """Whether new research on a project (or under a question) has a
    technical subject to belong to (migration 035): the question's, the
    project's graph record, or a capability the project is linked to."""
    cur.execute(
        "SELECT COALESCE((SELECT NOT q.subject_unresolved FROM questions q WHERE q.id = %(q)s), "
        "false) OR project_subject(%(p)s) IS NOT NULL OR EXISTS (SELECT 1 FROM projects "
        "WHERE id = %(p)s AND capability_id IS NOT NULL) AS ok",
        {"q": question_id, "p": project_id})
    return cur.fetchone()["ok"]


_NO_SUBJECT = ("research needs a technical subject: link the project to the capability, "
               "technology or design it is about, or name the subject")


@app.post("/questions")
def create_question(item: QuestionCreate):
    with db() as conn:
        with conn.cursor() as cur:
            subject = {"capability": None, "implementation": None}
            for kind, table, code in (
                    ("capability", "capabilities", item.subject_capability),
                    ("implementation", "implementations", item.subject_implementation)):
                if code:
                    cur.execute(f"SELECT id FROM {table} WHERE code = %s "
                                "AND status <> 'rejected'", (code,))
                    row = cur.fetchone()
                    if row is None:
                        raise HTTPException(status_code=404, detail=f"no live {kind} {code!r}")
                    subject[kind] = row["id"]
            if not any(subject.values()) and not _has_subject(cur, item.project_id,
                                                              item.parent_question_id):
                raise HTTPException(status_code=409, detail=_NO_SUBJECT)
            cur.execute(
                """
                INSERT INTO questions (
                    project_id,
                    parent_question_id,
                    question,
                    priority,
                    subject_capability_id,
                    subject_implementation_id
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    project_id,
                    parent_question_id,
                    question,
                    status,
                    priority,
                    subject_capability_id,
                    subject_implementation_id,
                    created_at;
                """,
                (
                    item.project_id,
                    item.parent_question_id,
                    item.question,
                    item.priority,
                    subject["capability"],
                    subject["implementation"],
                ),
            )

            result = cur.fetchone()

        conn.commit()

    return result


@app.post("/questions/{question_id}/status")
def set_question_status(question_id: int, item: QuestionStatus):
    """Move a question between candidate, open, answered and parked.

    Only ``open`` questions in ``active`` projects are turned into research
    jobs by backlog discovery.
    """
    if item.status not in QUESTION_STATUSES:
        raise HTTPException(
            status_code=422,
            detail=f"status must be one of {list(QUESTION_STATUSES)}",
        )
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE questions SET status = %s
                WHERE id = %s
                RETURNING id, project_id, question, status, priority;
                """,
                (item.status, question_id),
            )
            result = cur.fetchone()
        conn.commit()
    if result is None:
        raise HTTPException(status_code=404, detail="no such question")
    return result


# ---------------------------------------------------------------------------
# Backlog discovery
# ---------------------------------------------------------------------------

def _paused_job_types() -> frozenset:
    """Job types that are neither enqueued nor claimed (maintainer decision
    2026-12-10, Rev 2.0 focus): module synthesis and old-format build packs
    make material that containment holds back or that the Rev 2
    engineering-package format will redo. Candidate discovery and assessment
    resumed on 2026-12-12 (maintainer decision): research continues at its
    own priority, behind engineering. Queued
    jobs of these types wait; a job created with maintainer_focus in its
    input is still claimed. PAUSED_JOB_TYPES (comma-separated, may be empty)
    overrides the default."""
    env = os.environ.get("PAUSED_JOB_TYPES")
    if env is not None:
        return frozenset(t.strip() for t in env.split(",") if t.strip())
    # Broad catalogue expansion is suspended during consolidation (directive
    # 2026-12-14, section 8): need briefs, discovery and audits. Assessment
    # runs: it is keyed to a design's capability, and released projects
    # (instruction 2026-12-15, section 9) are reassessed.
    # The modular set folds into the graph (maintainer architecture
    # 2026-12-17): its synthesis jobs, system design included, stay paused;
    # capability progress is the graph's own gap view, so need-progress too.
    return frozenset({modular.MODULES, modular.SYSTEMS, research.BUILD_PACK, research.PROGRESS,
                      graph.REVIEW, modular.ROADMAP, modular.STANDARDS, modular.REVIEW,
                      research.NEED_BRIEF, research.DISCOVERY, audit.AUDIT})


#: A failed job of these types is queued once more for a second round of
#: attempts, RETRY_AFTER_HOURS after it failed (maintainer decision
#: 2026-12-10): most failures are malformed results, which a later sample
#: can get right, and a failed unit is otherwise never retried.
RETRY_TYPES = (modular.VERIFY, modular.REVIEW, graph.REVIEW, research.SAFETY,
               research.REVIEW, packs.REVIEW)
RETRY_AFTER_HOURS = 12
#: Only failures from the last RETRY_WINDOW_DAYS: older ones were often
#: failed on purpose (a merged project) or concern records since changed.
RETRY_WINDOW_DAYS = 14


def _retry_failed(cur) -> list:
    """Queue each failed job of RETRY_TYPES that failed between
    RETRY_AFTER_HOURS and RETRY_WINDOW_DAYS ago once more, unless it is a
    standard verification whose standard has changed since (a new job
    verifies the new spec)."""
    cur.execute(
        """
        UPDATE jobs
        SET status = 'queued', worker = 'unassigned', attempts = 0,
            lease_until = NULL, completed_at = NULL,
            error = 'second round; first round ended: ' || COALESCE(error, ''),
            input = COALESCE(input, '{}'::jsonb) || '{"retry_round": 1}'::jsonb
        WHERE status = 'failed'
          AND job_type = ANY(%s)
          AND completed_at < NOW() - make_interval(hours => %s)
          AND completed_at > NOW() - make_interval(days => %s)
          AND COALESCE((input->>'retry_round')::int, 0) < 1
          AND NOT (
                job_type = %s
                AND (input->>'spec_hash') IS DISTINCT FROM (
                    SELECT left(encode(sha256(convert_to(spec, 'UTF8')), 'hex'), 16)
                    FROM standards WHERE id = (input->>'standard_id')::int))
        RETURNING id, job_type, unit_key, priority
        """,
        (list(RETRY_TYPES), RETRY_AFTER_HOURS, RETRY_WINDOW_DAYS, modular.VERIFY),
    )
    return cur.fetchall()


def _enqueue(cur, *, unit_key, job_type, priority, payload,
             project_id=None, question_id=None, worker="unassigned"):
    # A paused type is still queued when the maintainer focuses it: the
    # claim takes such a job (Rev 2.0 pause).
    if job_type in _paused_job_types() and "maintainer_focus" not in payload:
        return None
    cur.execute(
        """
        INSERT INTO jobs (project_id, question_id, job_type, worker, priority, input, unit_key)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING
        RETURNING id, job_type, unit_key, priority, worker;
        """,
        (project_id, question_id, job_type, worker, min(max(priority, 0.0), 1.0),
         # A record in a payload can hold dates, which JSON has no form for (jobs 2811, 2812).
         Jsonb(json.loads(json.dumps(payload, default=str))), unit_key),
    )
    return cur.fetchone()


def _unit_exists(cur, unit_key) -> bool:
    cur.execute("SELECT 1 FROM jobs WHERE unit_key = %s", (unit_key,))
    return cur.fetchone() is not None


#: A maintainer release (steer 'release') starts a parked project's research
#: again: assessment, admission and reviews count only what came after it.
_RELEASE = ("(SELECT max(rd.id) FROM decisions rd "
            "WHERE rd.project_id = p.id AND rd.decision = 'release')")
_SINCE_RELEASE = ("{t}.created_at > COALESCE((SELECT max(rd.created_at) FROM decisions rd "
                  "WHERE rd.project_id = p.id AND rd.decision = 'release'), '-infinity')")


def _focus_categories(cur) -> list:
    """The focus-layer need categories. Technical domains never generate
    research (taxonomy directive 2026-12-14, section 3)."""
    cur.execute(
        "SELECT id, layer, name, scope, track FROM need_categories "
        "WHERE track = 'need' AND layer = ANY(%s) ORDER BY layer, id",
        (list(research.DISCOVERY_LAYERS),),
    )
    return cur.fetchall()


def _need_layers(cur) -> dict[str, int]:
    """Focus-layer need category name -> layer: what a technical-domain
    project can serve."""
    cur.execute(
        "SELECT name, layer FROM need_categories WHERE track = 'need' AND layer = ANY(%s) "
        "ORDER BY layer, id",
        (list(research.DISCOVERY_LAYERS),),
    )
    return {r["name"]: r["layer"] for r in cur.fetchall()}


def _latest_brief(cur, category_id) -> dict | None:
    cur.execute(
        "SELECT brief, created_at FROM need_briefs WHERE category_id = %s "
        "ORDER BY created_at DESC, id DESC LIMIT 1",
        (category_id,),
    )
    row = cur.fetchone()
    return row["brief"] if row else None


def _brief_needs(cur, budget: int) -> list:
    """Stage 0: a need brief per focus-layer category, refreshed every
    BRIEF_REFRESH_DAYS; discovery in a category waits for its brief."""
    period = int(time.time() // (research.BRIEF_REFRESH_DAYS * 86400))
    created = []
    for category in _focus_categories(cur):
        if len(created) >= budget:
            break
        cur.execute(
            "SELECT 1 FROM need_briefs WHERE category_id = %s "
            "AND created_at > NOW() - make_interval(days => %s)",
            (category["id"], research.BRIEF_REFRESH_DAYS),
        )
        if cur.fetchone():
            continue
        key = f"{research.NEED_BRIEF}:category:{category['id']}:{period}"
        if _unit_exists(cur, key):
            continue
        job = _enqueue(cur, unit_key=key, job_type=research.NEED_BRIEF,
                       priority=0.75,
                       payload={"category_id": category["id"],
                                **research.need_brief_input(category)})
        if job:
            created.append(job)
    return created


def _known_names(cur, category_id) -> list[str]:
    """Names discovery skips in a category: the projects listed under it
    (its own and those also listed there) and the duplicates merged into
    them."""
    listed = IN_CATEGORY.format(p="p", c="%(c)s")
    cur.execute(
        f"SELECT p.id, p.name FROM projects p WHERE {listed} "
        f"UNION SELECT m.id, m.name FROM projects m JOIN projects p ON p.id = m.merged_into "
        f"WHERE {listed} ORDER BY 1",
        {"c": category_id})
    return list(dict.fromkeys(r["name"] for r in cur.fetchall()))


def _capability_gaps(cur) -> list[dict]:
    """Approved capabilities on an approved map that have no approved
    implementation with field evidence (graph.need_detail's gaps), each once,
    most basic need layer first, with the need it was found under."""
    cur.execute("SELECT n.id, n.category_id, n.map, c.layer FROM needs n "
                "JOIN need_categories c ON c.id = n.category_id "
                "WHERE n.status = 'approved' AND n.map IS NOT NULL "
                "ORDER BY c.layer NULLS LAST, n.id")
    found = {}
    for need in cur.fetchall():
        on_map = {node.get("capability") for node in need["map"].get("nodes") or []
                  if isinstance(node, dict)}
        for gap in graph.need_detail(cur, need["id"])["gaps"]:
            if gap["capability"] in on_map:
                found.setdefault(gap["capability"], need)
    if not found:
        return []
    cur.execute("SELECT * FROM capabilities WHERE code = ANY(%s) AND status = 'approved'",
                (list(found),))
    caps = {r["code"]: r for r in cur.fetchall()}
    return [{"capability": caps[code], "category_id": need["category_id"],
             "layer": need["layer"]} for code, need in found.items() if code in caps]


def _capability_maps(cur, code) -> list[dict]:
    """The criteria of the approved maps that use a capability."""
    cur.execute("SELECT code, name, map FROM needs WHERE status = 'approved' "
                "AND map->'nodes' @> jsonb_build_array(jsonb_build_object('capability', %s::text)) "
                "ORDER BY code", (code,))
    return [research.map_criteria(n) for n in cur.fetchall()]


def _capability_technologies(cur, capability_id) -> list[dict]:
    """A capability's live technologies, each with its designs' names."""
    cur.execute("SELECT t.code, t.name, t.description, "
                "COALESCE(array_agg(d.name ORDER BY d.name) FILTER (WHERE d.id IS NOT NULL), "
                "'{}') AS designs "
                "FROM implementations t LEFT JOIN implementations d "
                "ON d.technology_id = t.id AND d.status <> 'rejected' "
                "WHERE t.capability_id = %s AND t.kind = 'technology' "
                "AND t.status <> 'rejected' GROUP BY t.id ORDER BY t.code", (capability_id,))
    return [{"code": r["code"], "name": r["name"],
             "description": research.clip_text(r["description"] or "", 300),
             "designs": r["designs"][:20]} for r in cur.fetchall()]


def _capability_known(cur, capability_id) -> list[str]:
    """Names capability discovery skips: the capability's implementations
    and the catalogue projects they realise."""
    cur.execute("SELECT i.name, p.name AS project FROM implementations i "
                "LEFT JOIN projects p ON p.id = i.project_id "
                "WHERE i.capability_id = %s AND i.status <> 'rejected' ORDER BY i.id",
                (capability_id,))
    names = []
    for r in cur.fetchall():
        names += [r["name"]] + ([r["project"]] if r["project"] else [])
    return list(dict.fromkeys(names))


def _discover_candidates(cur, budget: int) -> list:
    """Stage 1: scan each capability gap once per period (maintainer
    architecture 2026-12-17: research is keyed to capabilities and
    technologies; need briefs are history)."""
    period = int(time.time() // (research.DISCOVERY_PERIOD_DAYS * 86400))
    created = []
    locked = _locked(cur)
    for gap in _capability_gaps(cur):
        if len(created) >= budget:
            break
        cap = gap["capability"]
        if locked and not _capability_technologies(cur, cap["id"]):
            continue  # all a scan could add, the admission lock holds (maintainer 2026-12-27)
        key = f"{research.DISCOVERY}:capability:{cap['id']}:{period}"
        if _unit_exists(cur, key):
            continue
        # One waiting scan per capability: a new period does not queue a
        # second beside one that has not run yet.
        cur.execute("SELECT id FROM jobs WHERE job_type = %s AND status = 'queued' "
                    "AND input->>'capability_id' = %s AND unit_key LIKE %s "
                    "ORDER BY created_at, id",
                    (research.DISCOVERY, str(cap["id"]),
                     f"{research.DISCOVERY}:capability:%"))
        waiting = [r["id"] for r in cur.fetchall()]
        if waiting:
            if len(waiting) > 1:
                cur.execute("DELETE FROM jobs WHERE id = ANY(%s)", (waiting[1:],))
            continue
        payload = {"capability_id": cap["id"], "category_id": gap["category_id"],
                   **research.capability_discovery_input(
                       cap, _capability_maps(cur, cap["code"]),
                       _capability_technologies(cur, cap["id"]),
                       _capability_known(cur, cap["id"]))}
        priority = research.LAYER_SCORE.get(gap["layer"], 0.4) * 0.6
        job = _enqueue(cur, unit_key=key, job_type=research.DISCOVERY,
                       priority=priority, payload=payload)
        if job:
            created.append(job)
    return created


def _served(cur, project_id) -> dict:
    """What a project serves, from its graph record (capability_serves): the
    needs and need categories, and the most basic layer among them. Only a
    project with no graph record falls back to the category it was filed
    under and its stored layer (history)."""
    cur.execute(
        "WITH subj AS (SELECT i.capability_id FROM implementations i "
        "WHERE i.id = project_subject(%(p)s) UNION SELECT capability_id FROM projects "
        "WHERE id = %(p)s AND capability_id IS NOT NULL) "
        "SELECT DISTINCT nc.name AS category, nc.layer, n.code AS need, s.basis "
        "FROM subj JOIN capability_serves s ON s.capability_id = subj.capability_id "
        "LEFT JOIN needs n ON n.id = s.need_id "
        "JOIN need_categories nc ON nc.id = COALESCE(s.category_id, n.category_id) "
        "ORDER BY nc.layer NULLS LAST, nc.name, n.code", {"p": project_id})
    rows = cur.fetchall()
    if rows:
        layers = [r["layer"] for r in rows if r["layer"] is not None]
        return {"serves": rows, "layer": min(layers) if layers else None, "graph": True}
    cur.execute("SELECT p.maslow_level AS layer, c.name AS category FROM projects p "
                "LEFT JOIN need_categories c ON c.id = p.category_id WHERE p.id = %s",
                (project_id,))
    p = cur.fetchone() or {}
    return {"serves": ([{"category": p["category"], "layer": p["layer"], "need": None,
                         "basis": "filed category (history)"}] if p.get("category") else []),
            "layer": p.get("layer"), "graph": False}


def _project_design(cur, project_id) -> dict | None:
    """A project's live design, with its technology and capability."""
    cur.execute("SELECT t.code AS technology, t.name AS technology_name, c.* "
                "FROM implementations d JOIN implementations t ON t.id = d.technology_id "
                "JOIN capabilities c ON c.id = d.capability_id AND c.status <> 'rejected' "
                "WHERE d.project_id = %s AND d.status <> 'rejected' "
                "ORDER BY d.status = 'approved' DESC, d.id LIMIT 1", (project_id,))
    return cur.fetchone()


def _assess_candidates(cur, budget: int) -> list:
    """Stage 2: assess each discovered candidate once, and once again after
    each maintainer release."""
    cur.execute(
        """
        SELECT p.id, p.name, p.summary, p.source_uris, p.maslow_level AS layer,
               c.name AS category, p.category_id, c.track, """ + _RELEASE + """ AS released
        FROM projects p LEFT JOIN need_categories c ON c.id = p.category_id
        WHERE p.status = 'candidate'
          AND NOT EXISTS (SELECT 1 FROM assessments a WHERE a.project_id = p.id
                          AND """ + _SINCE_RELEASE.format(t="a") + """)
        ORDER BY p.priority DESC, p.maslow_level NULLS LAST, p.id
        """
    )
    created = []
    options = None
    for project in cur.fetchall():
        if len(created) >= budget:
            break
        key = f"{research.ASSESSMENT}:project:{project['id']}" + (
            f":release:{project['released']}" if project["released"] else "")
        if _unit_exists(cur, key):
            continue
        # A design is judged against its capability and the maps that use
        # it. Without one it cannot be admitted, so it is not assessed.
        design = _project_design(cur, project["id"])
        if design is not None:
            project["capability"] = research.capability_context(
                design, _capability_maps(cur, design["code"]),
                {"code": design["technology"], "name": design["technology_name"]})
        elif research.admission_needs_map():
            continue
        elif project["category_id"]:
            project["brief"] = _latest_brief(cur, project["category_id"])
        # What it serves comes from its graph record (closeout 2026-12-17);
        # only a project without one is asked which needs a domain serves.
        served = _served(cur, project["id"])
        project["serves"] = served["serves"]
        if served["layer"] is not None:
            project["layer"] = served["layer"]
        if project["track"] == research.DOMAIN and not served["graph"]:
            options = options if options is not None else list(_need_layers(cur))
            project["serves_options"] = options
            priority = research.DOMAIN_ASSESSMENT_PRIORITY
        else:
            priority = research.LAYER_SCORE.get(project["layer"], 0.4) * 0.7
        # A design found under a workstream or the maintainer's focus is assessed
        # under it, so the assessment is claimed as the scan was (maintainer
        # 2026-12-27: woodshop assessments queued on 2026-12-20 starved a week).
        cur.execute("SELECT d.input FROM projects p JOIN jobs d ON d.id = p.discovered_by_job "
                    "WHERE p.id = %s", (project["id"],))
        found = (cur.fetchone() or {}).get("input") or {}
        tag = {k: found[k] for k in ("maintainer_focus", "workstream", "ranked_capability") if k in found}
        job = _enqueue(cur, unit_key=key, job_type=research.ASSESSMENT,
                       priority=priority,
                       payload={**research.assessment_input(project), **tag},
                       project_id=project["id"])
        if job:
            created.append(job)
    return created


def _admit(cur) -> list:
    """Stage 3: autonomous admission under rubric v1 (policy section 4a)."""
    cur.execute("SELECT count(*) AS n FROM projects WHERE status = 'active'")
    slots = research.max_active_projects() - cur.fetchone()["n"]
    if slots <= 0:
        return []
    # Research addresses an existing capability requirement (semantic
    # consolidation 2026-12-14, directive section 6): a candidate is admitted
    # only when it realises a capability on an approved map.
    on_map = ("""
          AND EXISTS (
              SELECT 1 FROM implementations i
              JOIN capabilities cap ON cap.id = i.capability_id AND cap.status <> 'rejected'
              JOIN needs n ON n.status = 'approved' AND n.map->'nodes'
                   @> jsonb_build_array(jsonb_build_object('capability', cap.code))
              WHERE i.project_id = p.id AND i.status <> 'rejected')"""
              if research.admission_needs_map() else "")
    cur.execute(
        """
        SELECT DISTINCT ON (p.id) p.id, p.name, p.source_uris, a.composite,
               a.scores, a.requirements, a.rationale, c.track, c.name AS category,
               (SELECT count(*) FROM evidence e WHERE e.project_id = p.id) AS evidence_rows,
               COALESCE(p.form = 'software', p.form IS NULL AND EXISTS (
                   SELECT 1 FROM need_categories sc WHERE sc.name = ANY(%s)
                       AND (sc.id = p.category_id OR EXISTS (
                           SELECT 1 FROM project_categories spc WHERE spc.project_id = p.id
                           AND spc.category_id = sc.id AND spc.reason = %s)))) AS software
        FROM projects p JOIN assessments a ON a.project_id = p.id
             AND """ + _SINCE_RELEASE.format(t="a") + """
        LEFT JOIN need_categories c ON c.id = p.category_id
        WHERE p.status = 'candidate'""" + on_map + """
        ORDER BY p.id, a.created_at DESC
        """,
        (list(research.SOFTWARE_CATEGORIES), research.FORMER_PRIMARY),
    )
    eligible = [
        row for row in cur.fetchall()
        if row["composite"] >= research.ADMIT_THRESHOLD
        and row["scores"]["evidence"] >= research.ADMIT_MIN_EVIDENCE
        and research.admission_case_made(row["requirements"])
        and len(row["source_uris"]) + row["evidence_rows"] >= research.ADMIT_MIN_SOURCES
    ]
    # Standalone software goes behind (section 4m); technical domains get
    # no bump (taxonomy directive 2026-12-14).
    eligible.sort(key=lambda r: (
        -(r["composite"] + research.admission_attention(r["software"])),
        r["id"]))
    admitted = []
    for row in eligible[:slots]:
        cur.execute("UPDATE projects SET status = 'active' WHERE id = %s", (row["id"],))
        cur.execute(
            "UPDATE questions SET status = 'open' "
            "WHERE project_id = %s AND status = 'candidate'",
            (row["id"],),
        )
        cur.execute(
            """
            INSERT INTO decisions (project_id, decision, rationale, author, policy_revision)
            VALUES (%s, 'admit', %s, %s, %s)
            """,
            (row["id"],
             f"composite {row['composite']:.3f} >= {research.ADMIT_THRESHOLD}; "
             f"evidence {row['scores']['evidence']:.2f}; {row['rationale'][:1500]}",
             research.DECISION_AUTHOR, research.POLICY_REVISION),
        )
        admitted.append({"project_id": row["id"], "composite": row["composite"]})
    return admitted


def _subject_brief(cur, capability_id, implementation_id) -> dict | None:
    """The technical subject a piece of research is about, by name."""
    if implementation_id:
        row = knowledge.implementation_row(cur, nid=implementation_id)
        if row:
            return {"type": row["kind"], "code": row["code"], "name": row["name"],
                    "capability": row["capability"],
                    "description": research.clip_text(row["description"] or "", 600)}
    if capability_id:
        cur.execute("SELECT code, name, purpose FROM capabilities WHERE id = %s",
                    (capability_id,))
        row = cur.fetchone()
        if row:
            return {"type": "capability", "code": row["code"], "name": row["name"],
                    "description": research.clip_text(row["purpose"] or "", 600)}
    return None


#: A capability is worked on when it is a node of an approved map, or when it
#: is approved and linked to a human need (maintainer 2026-12-22: the maps are
#: deferred, and a capability added since is on none). A link to a technical
#: domain alone does not bring one in. s: capability_serves, sn: its category,
#: sc: its capability.
_WORKED = "(s.basis = 'map' OR (sn.track = 'need' AND sc.status = 'approved'))"
_WORKED_JOIN = ("capability_serves s JOIN need_categories sn ON sn.id = s.category_id "
                "JOIN capabilities sc ON sc.id = s.capability_id")

#: The open questions the literature stage researches (q: the question, p:
#: its project, if any).
_FOR_LITERATURE = f"""q.status = 'open' AND NOT q.subject_unresolved
          AND (p.status = 'active'
               OR (q.project_id IS NULL AND EXISTS (
                   SELECT 1 FROM {_WORKED_JOIN} WHERE {_WORKED}
                   AND s.capability_id = COALESCE(q.subject_capability_id,
                       (SELECT i.capability_id FROM implementations i
                        WHERE i.id = q.subject_implementation_id AND i.status <> 'rejected')))))"""


def _collect_literature(cur, budget: int) -> list:
    """Stage 4: research each open question about a technical subject: those
    of active projects, and those with no project whose subject's capability
    is worked on (_WORKED; closeout 2026-12-17: capability and technology
    research needs no engineering project)."""
    cur.execute(
        f"""
        SELECT q.id, q.project_id, q.question, q.priority, p.code AS project_code,
               p.name AS project_name, q.subject_capability_id, q.subject_implementation_id
        FROM questions q LEFT JOIN projects p ON p.id = q.project_id
        WHERE {_FOR_LITERATURE}
        ORDER BY COALESCE(p.priority, false) DESC, COALESCE(q.priority, 0.5) DESC, q.id
        """
    )
    created = []
    for question in cur.fetchall():
        if len(created) >= budget:
            break
        key = f"{research.LITERATURE}:question:{question['id']}"
        if _unit_exists(cur, key):
            continue
        question["subject"] = _subject_brief(cur, question["subject_capability_id"],
                                             question["subject_implementation_id"])
        job = _enqueue(cur, unit_key=key, job_type=research.LITERATURE,
                       priority=question["priority"] if question["priority"] is not None else 0.5,
                       payload=research.literature_input(question),
                       project_id=question["project_id"], question_id=question["id"])
        if job:
            created.append({**job, "question_id": question["id"]})
    return created


# ---------------------------------------------------------------------------
# Capability ranking (maintainer 2026-12-20)
# ---------------------------------------------------------------------------


#: Who applies returned technology reviews (maintainer 2026-12-20).
REVIEW_RULE_BY = ("maintainer (delegation 2026-12-14; technology review rule, "
                  "applied by the maintenance pass)")


#: What a review finding is about when the review rule itself puts it right:
#: the maturity it replaces and the hazards it adds.
_RULE_CORRECTS = re.compile(r"^(evidence_maturity|supported_maturity|failure_modes?|missing_hazards?|"
                            r"hazards?)$")


def _rule_approves() -> bool:
    """Whether the review rule approves technologies. The maintainer held
    all candidate technologies on 2026-12-26 (approval review of publication
    85849b80): a record whose review passes waits for the maintainer's
    decision. RULE_APPROVES=1 restores the automatic approval."""
    return os.environ.get("RULE_APPROVES", "0") == "1"


def _uncorrected(findings, external: bool = False) -> list[str]:
    """The attributes of a review's findings that the review rule does not
    correct, in order, each once: those it finds wrong and, while approvals
    are held or when the review is an external one (no job), those it finds
    unsupported."""
    verdicts = ("contradicted",) if _rule_approves() and not external else (
        "contradicted", "unsupported")
    out: list[str] = []
    for f in findings or []:
        if not isinstance(f, dict) or f.get("verdict") not in verdicts:
            continue
        attribute = str(f.get("attribute") or "claim").strip().lower()
        if not _RULE_CORRECTS.match(attribute) and attribute not in out:
            out.append(attribute)
    return out


def _apply_technology_reviews(cur, budget: int) -> dict:
    """Stage 17: a candidate technology's returned graph-review is applied
    under the maintainer's technology review rule (2026-12-17, automatic from
    2026-12-20). The review's sourced maturity becomes the record's and the
    hazards it lists join its failure modes. The record is then approved,
    naming the review, when the review recommends approve, or revise and the
    record is neither safety-critical nor medical; while approvals are held
    (_rule_approves) it is marked ready for the maintainer instead and gets
    no further review. A revise that finds a claim
    wrong which the rule does not correct (anything but the maturity and the
    hazards) is not applied: the record waits, unchanged, for its correction
    (_rank_review; follow-up audit 2026-12-22). A safety-critical or
    medical record whose first review recommends revise is corrected and
    reviewed again (stage 13); one whose later review still does, and any
    record whose review recommends reject, waits for the maintainer, as does
    a technology whose capability is a candidate. An external review (no job)
    is never applied: it only asks for a correction. APPLY_REVIEWS=0 stops it."""
    if os.environ.get("APPLY_REVIEWS", "1") == "0":
        return {}
    cur.execute(
        "SELECT i.*, r.id AS review_id, r.job_id AS review_job, r.reviewer, r.recommendation, "
        "r.missing_hazards, r.findings, r.supported_maturity_min AS lo, "
        "r.supported_maturity_max AS hi, "
        "(SELECT count(*) FROM graph_reviews e WHERE e.subject_type = 'implementation' "
        " AND e.subject_id = i.id AND e.job_id IS NOT NULL) AS reviews "
        "FROM implementations i JOIN capabilities c ON c.id = i.capability_id "
        "JOIN LATERAL (SELECT * FROM graph_reviews g WHERE g.subject_type = 'implementation' "
        " AND g.subject_id = i.id ORDER BY g.created_at DESC, g.id DESC LIMIT 1) r "
        " ON r.revision = i.revision "
        "WHERE i.kind = 'technology' AND i.status = 'candidate' AND c.status = 'approved' "
        "AND r.job_id IS NOT NULL ORDER BY r.id")
    out: dict[str, Any] = {"approved": [], "ready": [], "corrected": [], "held": [],
                           "hazards_dropped": 0}
    applied: list[dict] = []
    update_id = None
    for row in cur.fetchall():
        if len(applied) >= budget:
            break
        careful = row["safety_critical"] or graph._medical(cur, "implementations", row)
        rec = row["recommendation"]
        if rec == "reject" or (careful and rec != "approve" and row["reviews"] > 1):
            out["held"].append(row["code"])
            continue
        wrong = _uncorrected(row["findings"]) if rec == "revise" else []
        if wrong:
            out["held"].append(f"{row['code']}: review {row['review_id']} finds wrong, and the "
                               f"rule does not correct: {', '.join(wrong)[:200]}")
            continue
        failure_modes = list(row["failure_modes"] or [])
        added = []
        for hazard in row["missing_hazards"] or []:
            text = graph.review_hazard(hazard)
            if text is None:
                out["hazards_dropped"] += 1
            elif text not in failure_modes and text not in added:
                added.append(text)
        lo, hi = row["claimed_maturity_min"], row["claimed_maturity_max"]
        if row["lo"] is not None:
            lo, hi = row["lo"], max(row["lo"], row["hi"] if row["hi"] is not None else row["lo"])
        if update_id is None:
            cur.execute("INSERT INTO graph_updates (origin, proposed_by, summary, payload) "
                        "VALUES ('maintainer', %s, %s, '{}'::jsonb) RETURNING id",
                        (REVIEW_RULE_BY, "returned technology reviews applied: sourced "
                                         "maturity and the hazards they list"))
            update_id = cur.fetchone()["id"]
        cur.execute("SAVEPOINT review_rule")
        cur.execute("UPDATE implementations SET claimed_maturity_min = %s, "
                    "claimed_maturity_max = %s, failure_modes = %s, update_id = %s, "
                    "updated_at = NOW(), revision = nextval('graph_revision') WHERE id = %s",
                    (lo, hi, Jsonb(failure_modes + added), update_id, row["id"]))
        to = f"maturity E{lo}-E{hi} as it sourced" if row["lo"] is not None else "maturity unchanged"
        record = {"code": row["code"], "review": row["review_id"], "job": row["review_job"],
                  "recommendation": rec, "maturity": f"E{lo}-E{hi}", "hazards_added": added,
                  "before": {"claimed_maturity_min": row["claimed_maturity_min"],
                             "claimed_maturity_max": row["claimed_maturity_max"],
                             "failure_modes": row["failure_modes"],
                             "update_id": row["update_id"]}}
        if (rec == "approve" or not careful) and not _rule_approves():
            record["action"] = READY
            out["ready"].append(row["code"])
        elif rec == "approve" or not careful:
            check = (f"graph-review {row['review_id']} (job {row['review_job']}, "
                     f"{row['reviewer']}) recommended {rec}; applied: {to}, the {len(added)} "
                     f"hazards it listed added to the failure modes")[:500]
            status, body = graph.decide(cur, "implementations", row["id"], graph.GraphDecision(
                decision="approved", decided_by=REVIEW_RULE_BY, independent_check=check,
                note=f"technology review rule: graph-review {row['review_id']} recommended {rec}"))
            if status != 200:
                cur.execute("ROLLBACK TO SAVEPOINT review_rule")
                out["held"].append(f"{row['code']}: {body.get('detail')}")
                continue
            record["action"] = "approved"
            out["approved"].append(row["code"])
        else:
            record["action"] = "corrected, to be reviewed again"
            out["corrected"].append(row["code"])
        cur.execute("RELEASE SAVEPOINT review_rule")
        applied.append(record)
    if update_id is not None:
        cur.execute("UPDATE graph_updates SET payload = %s, counts = %s WHERE id = %s",
                    (Jsonb({"applied_reviews": applied}),
                     Jsonb({"approved": len(out["approved"]), "ready": len(out["ready"]),
                            "corrected": len(out["corrected"])}), update_id))
        out["update"] = update_id
    return out


#: The review rule's action on a record whose review passed while approvals
#: are held: the record waits for the maintainer's decision.
READY = "ready for the maintainer"


def _ready(cur, row: dict, review: dict) -> bool:
    """Whether the record's last change was the review rule applying this
    review and leaving the record ready for the maintainer."""
    if row.get("update_id") is None:
        return False
    cur.execute("SELECT 1 FROM graph_updates WHERE id = %s AND proposed_by = %s "
                "AND payload->'applied_reviews' @> %s",
                (row["update_id"], REVIEW_RULE_BY,
                 Jsonb([{"review": review["id"], "action": READY}])))
    return cur.fetchone() is not None


def _advance_capabilities(cur, budget: int) -> list:
    """Stage 18: keep the worker supplied. When the claimable queue falls
    below RANK_LOW, queue work up to RANK_TARGET: each item goes to the
    workstream furthest below its share of the allocation, and within it to
    the best-ranked capability that has a next stage of work (_rank_next).
    Paused types are queued with maintainer focus so they are claimed. Jobs
    starved past RANK_STALE_HOURS do not count as work in hand; all queued work
    together is held below twice the target."""
    low, target = research.rank_levels()
    have = _rank_queue(cur)
    if target <= 0 or have >= low:
        return []
    room = min(budget, target - have, 2 * target - _rank_queue(cur, every=True))
    if room <= 0:
        return []
    shares = research.rank_shares()
    done = _rank_done(cur, set(shares))
    caps = _rank_capabilities(cur)
    cur.execute("SELECT DISTINCT c.code FROM implementations d JOIN capabilities c ON c.id = d.capability_id "
                "WHERE d.code LIKE %s AND d.status <> 'rejected'", (research.PACK_PREFIX + "%",))
    pack_caps = {r["code"] for r in cur.fetchall()}
    members = {s: [c for c in caps if _rank_member(s, c["code"], pack_caps)] for s in shares}
    used: dict[str, int] = {}
    spent: set = set()  # (stream, capability) with no next stage this pass
    created, streams = [], set(shares)
    while len(created) < room and streams:
        stream = _rank_pick(shares, done, streams)
        job = None
        for cap in members[stream]:
            if (used.get(cap["code"], 0) >= research.RANK_PER_CAPABILITY
                    or (stream, cap["code"]) in spent):
                continue
            job = _rank_next(cur, stream, cap)
            if job:
                used[cap["code"]] = used.get(cap["code"], 0) + 1
                break
            spent.add((stream, cap["code"]))
        if job is None:
            streams.discard(stream)
            continue
        done[stream] = done.get(stream, 0) + research.RANK_NOMINAL_HOURS
        created.append({**job, "workstream": stream, "capability": cap["code"]})
    return created


def _rank_pick(shares: dict, done: dict, streams: set) -> str:
    """The workstream furthest below its share of the work queued so far."""
    total = sum(done.get(s, 0) for s in shares) or 1
    return max(sorted(streams), key=lambda s: (shares[s] - done.get(s, 0) / total, shares[s]))


def _rank_member(stream: str, code: str, pack_caps: set) -> bool:
    named = research.WORKSTREAM_PREFIXES
    if stream in named:
        return code.startswith(named[stream])
    if stream == "packs":
        return code in pack_caps
    if stream in ("library", "economics"):
        return code in pack_caps or any(code.startswith(p) for p in named.values())
    if stream == "exploratory":
        return code not in pack_caps and not any(code.startswith(p) for p in named.values())
    return True  # rationalisation: any capability


def _rank_queue(cur, every: bool = False) -> int:
    """Work in hand: queued jobs a worker may claim, and open questions the
    literature stage has still to turn into jobs. A job queued more than
    RANK_STALE_HOURS ago is starved, not in hand (maintainer 2026-12-27: a
    blocked job never holds the ranking step off); every counts it too."""
    cur.execute("SELECT count(*) AS n FROM jobs WHERE status = 'queued' "
                "AND (NOT (job_type = ANY(%s)) OR input ? 'maintainer_focus') "
                "AND (%s OR created_at > NOW() - make_interval(hours => %s))",
                (sorted(_paused_job_types()), every, research.RANK_STALE_HOURS))
    queued = cur.fetchone()["n"]
    cur.execute("SELECT count(*) AS n FROM questions q LEFT JOIN projects p ON p.id = q.project_id "
                f"WHERE {_FOR_LITERATURE} "
                "AND NOT EXISTS (SELECT 1 FROM jobs j WHERE j.unit_key = %s || q.id)",
                (f"{research.LITERATURE}:question:",))
    return queued + cur.fetchone()["n"]


def _rank_done(cur, streams: set) -> dict:
    """Job hours of each workstream in the window: a job's start to its end, or to
    now while it runs; a job not yet started counts RANK_NOMINAL_HOURS (directive
    2026-12-22, item 1: the allocation is by time worked, not by jobs). The two
    workstreams of the directive count every job of their kind, whoever queued
    it: reviews for "rationalisation", literature for "packs". A topic
    workstream named in RANK_SHARES counts the jobs tagged with it, by this
    step or by the maintainer's allocation batches."""
    topics = sorted(streams - {"packs", "rationalisation"})
    cur.execute(
        "WITH tagged AS (SELECT job_type, COALESCE(input->>'workstream', "
        "substring(input->'maintainer_focus'->>'focus' FROM 'workstream allocation: (.*)')) AS tag, "
        "CASE WHEN started_at IS NULL THEN %s ELSE "
        "extract(epoch FROM COALESCE(completed_at, NOW()) - started_at) / 3600.0 END AS hours "
        "FROM jobs WHERE created_at > NOW() - make_interval(days => %s) "
        "AND status IN ('queued', 'running', 'completed')) "
        "SELECT CASE WHEN tag = ANY(%s) THEN tag WHEN job_type = ANY(%s) THEN 'rationalisation' "
        "WHEN job_type = ANY(%s) THEN 'packs' END AS stream, sum(hours) AS n FROM tagged GROUP BY 1",
        (research.RANK_NOMINAL_HOURS, research.RANK_WINDOW_DAYS, topics,
         [graph.REVIEW, packs.REVIEW], [research.LITERATURE, library.RESEARCH]))
    return {r["stream"]: float(r["n"]) for r in cur.fetchall() if r["stream"]}


def _gap_ids(cur, capability_ids: list) -> set:
    """The capabilities among these that are gaps: a human need requires the
    capability (an active link of relevance 'required' to a need or to its
    category) and no approved technology or design with supported field
    evidence (E3 or more) provides it, filed under it or as a secondary
    capability. No map is consulted: the maps are deferred (maintainer
    2026-12-22). On the maps as they stood it gives the gaps they gave."""
    cur.execute(
        "SELECT DISTINCT l.capability_id FROM capability_links l "
        "JOIN need_categories c ON c.id = l.category_id "
        "WHERE l.status = 'active' AND l.relevance = 'required' AND c.track = 'need' "
        "AND l.capability_id = ANY(%s)", (capability_ids,))
    required = {r["capability_id"] for r in cur.fetchall()}
    cur.execute(
        "SELECT i.id, i.capability_id FROM implementations i "
        "WHERE i.status = 'approved' AND i.capability_id = ANY(%s) "
        "UNION SELECT i.id, t.capability_id FROM technology_capabilities t "
        "JOIN implementations i ON i.id = t.technology_id "
        "WHERE t.status = 'active' AND i.status = 'approved' AND t.capability_id = ANY(%s)",
        (capability_ids, capability_ids))
    rows = cur.fetchall()
    supported = graph._supported(cur, [r["id"] for r in rows])
    return required - {r["capability_id"] for r in rows if supported.get(r["id"], 0) >= 3}


def _rank_capabilities(cur) -> list:
    """Approved capabilities on an approved map or linked to a human need
    (_WORKED), best first: by the productive systems of research.RANK_SYSTEMS,
    then the most basic need layer, a gap (_gap_ids) before a met capability,
    then the longest without work."""
    cur.execute(
        """
        SELECT c.id, c.code, c.name, min(cat.layer) AS layer,
               (array_agg(s.category_id ORDER BY cat.layer NULLS LAST, s.category_id))[1] AS category_id,
               EXTRACT(EPOCH FROM NOW() - GREATEST(
                   (SELECT max(q.created_at) FROM questions q
                    LEFT JOIN implementations i ON i.id = q.subject_implementation_id
                    WHERE q.subject_capability_id = c.id OR i.capability_id = c.id),
                   (SELECT max(j.created_at) FROM jobs j
                    WHERE j.input->>'ranked_capability' = c.code))) / 86400 AS idle_days
        FROM capabilities c
        JOIN capability_serves s ON s.capability_id = c.id
        JOIN need_categories cat ON cat.id = s.category_id
        WHERE c.status = 'approved' AND (s.basis = 'map' OR cat.track = 'need')
        GROUP BY c.id
        """)
    caps = cur.fetchall()
    gaps = _gap_ids(cur, [c["id"] for c in caps])
    for c in caps:
        idle = research.RANK_IDLE_DAYS if c["idle_days"] is None else float(c["idle_days"])
        c["gap"] = c["id"] in gaps
        c["score"] = (research.LAYER_SCORE.get(c["layer"], 0.2) + (0.5 if c["gap"] else 0)
                      + min(idle, research.RANK_IDLE_DAYS) * 0.02)
    return sorted(caps, key=lambda c: (research.rank_system(c["code"]), -c["score"], c["code"]))


def _rank_next(cur, stream: str, cap: dict) -> dict | None:
    """The next stage of work on a capability for a workstream, queued, or
    None when there is none: a scan for designs while it has no technology,
    a review of each candidate technology, then questions on technologies
    and on the capability while their findings are few. A capability ready
    for engineering is the maintainer's to start (_ready_for_engineering)."""
    if stream == "rationalisation":
        return _rank_review(cur, stream, cap)
    if stream in ("library", "economics"):
        return _rank_question(cur, stream, cap, stream, None)
    if stream == "packs":
        # Literature for engineering requirements only (directive 2026-12-22, item 3):
        # the design being drafted and the technology it realises, no general question
        # on the capability.
        steps = [_rank_pack_question, _rank_review, _rank_technology_question]
    else:
        steps = [_rank_discovery, _rank_review, _rank_technology_question, _rank_capability_question]
    for step in steps:
        job = step(cur, stream, cap)
        if job:
            return job
    return None


def _locked(cur) -> bool:
    """Whether the technology admission lock stands now (maintainer 2026-12-27: what the lock
    would hold is not researched for; that capacity goes to the article pilot)."""
    lock = graph.admission_lock(cur)
    return bool(lock and lock["live"])


def _article_question_waiting(cur, tech) -> bool:
    """The article question on the technology was asked and its literature job has not ended."""
    text = research.RANK_QUESTIONS["article"].format(name=tech["name"], technology="")
    cur.execute("SELECT 1 FROM questions q JOIN jobs j ON j.unit_key = %s || q.id "
                "WHERE q.question = %s AND j.status IN ('queued', 'running') LIMIT 1",
                (f"{research.LITERATURE}:question:", text))
    return cur.fetchone() is not None


def _queue_articles(cur) -> list:
    """The article pilot (maintainer 2026-12-27, annex decision 11): each pilot technology with no
    article job gets one. One with fewer than articles.MIN_SOURCED sourced statements is first
    asked its article question once, and gets its article from what there is when that has been
    answered. The pilot list bounds it, so it runs whatever the queue holds. A technology whose
    article jobs failed articles.ATTEMPTS times waits for the maintainer; one with an article
    returned gets no other."""
    created = []
    for code in articles.PILOT:
        cur.execute("SELECT t.*, c.code AS capability_code, c.name AS capability_name, "
                    "c.purpose AS capability_purpose FROM implementations t "
                    "JOIN capabilities c ON c.id = t.capability_id "
                    "WHERE t.code = %s AND t.kind = 'technology' AND t.status <> 'rejected'", (code,))
        tech = cur.fetchone()
        if tech is None:
            continue
        cur.execute("SELECT status FROM jobs WHERE unit_key LIKE %s", (f"{articles.KEY}:{code}:%",))
        states = [r["status"] for r in cur.fetchall()]
        if any(s != "failed" for s in states) or len(states) >= articles.ATTEMPTS:
            continue
        m = articles.material(cur, tech)
        cap = {"id": tech["capability_id"], "code": tech["capability_code"], "name": tech["capability_name"]}
        if not articles.ready(m):
            job = _rank_question(cur, "articles", cap, "article", tech)
            if job:
                created.append({**job, "technology": code, "for": "material"})
            if job or _article_question_waiting(cur, tech):
                continue
        job = _enqueue(cur, unit_key=f"{articles.KEY}:{code}:{len(states) + 1}",
                       job_type=research.BUILD_PACK, priority=articles.PRIORITY,
                       payload=json.loads(json.dumps({**articles.job_input(m), "ranked_capability": cap["code"]},
                                                     default=str)))
        if job:
            created.append({**job, "technology": code, "for": "article"})
    return created


def _starved(cur) -> list:
    """Queued jobs a worker may claim that have waited past RANK_STALE_HOURS,
    by type and worker, for the maintainer to see."""
    cur.execute("SELECT job_type, worker, count(*) AS jobs, min(created_at) AS since FROM jobs "
                "WHERE status = 'queued' AND (NOT (job_type = ANY(%s)) OR input ? 'maintainer_focus') "
                "AND created_at <= NOW() - make_interval(hours => %s) "
                "GROUP BY job_type, worker ORDER BY min(created_at)",
                (sorted(_paused_job_types()), research.RANK_STALE_HOURS))
    return cur.fetchall()


def _rank_tag(stream: str, cap: dict, paused: bool) -> dict:
    tag = {"workstream": stream, "ranked_capability": cap["code"]}
    if paused:
        tag["maintainer_focus"] = {"focus": f"capability ranking: {stream}", "pick": False,
                                   "note": "Queued by the capability ranking step under the "
                                           "maintainer's workstream allocation."}
    return tag


def _rank_focus(cur, job_id, stream, cap):
    """Focus a queued job of a paused type that nobody focused, so it is
    claimed; None if it is running, not paused, or focused already."""
    cur.execute("UPDATE jobs SET input = input || %s WHERE id = %s AND status = 'queued' "
                "AND job_type = ANY(%s) AND NOT input ? 'maintainer_focus' "
                "RETURNING id, job_type, unit_key, priority",
                (Jsonb(_rank_tag(stream, cap, True)), job_id, sorted(_paused_job_types())))
    return cur.fetchone()


def _rank_discovery(cur, stream, cap):
    """A scan for designs of a capability with no technology or, in a named
    workstream (the woodshop and aquaponics; maintainer 2026-12-27), with fewer
    designs than technologies: the period's waiting scan is focused, or one is
    queued, with the technologies the designs should realise."""
    techs = _capability_technologies(cur, cap["id"])
    if not techs and _locked(cur):
        return None
    short = (stream in research.WORKSTREAM_PREFIXES
             and sum(len(t["designs"]) for t in techs) < len(techs))
    if techs and not short:
        return None
    period = int(time.time() // (research.DISCOVERY_PERIOD_DAYS * 86400))
    key = f"{research.DISCOVERY}:capability:{cap['id']}:{period}"
    cur.execute("SELECT id FROM jobs WHERE job_type = %s AND status IN ('queued', 'running') "
                "AND input->>'capability_id' = %s ORDER BY id LIMIT 1",
                (research.DISCOVERY, str(cap["id"])))
    waiting = cur.fetchone()
    if waiting:
        return _rank_focus(cur, waiting["id"], stream, cap)
    if _unit_exists(cur, key):
        return None
    cur.execute("SELECT * FROM capabilities WHERE id = %s", (cap["id"],))
    row = cur.fetchone()
    payload = {"capability_id": cap["id"], "category_id": cap["category_id"],
               **research.capability_discovery_input(
                   row, _capability_maps(cur, cap["code"]), techs, _capability_known(cur, cap["id"])),
               **_rank_tag(stream, cap, True)}
    return _enqueue(cur, unit_key=key, job_type=research.DISCOVERY,
                    priority=research.LAYER_SCORE.get(cap["layer"], 0.4) * 0.6,
                    payload=json.loads(json.dumps(payload, default=str)))


#: Corrections a technology gets before it waits for the maintainer
#: (instruction of 2026-12-26, section 8: a fourth rejection goes to the
#: exception queue). Failed jobs do not count.
CORRECTION_LIMIT = 3


def _review_ask(review: dict) -> dict:
    """What a review asked of a record: its recommendation and summary, and
    the findings it did not confirm, for the next run to check."""
    return {"id": review["id"], "revision": review["revision"],
            "recommendation": review["recommendation"], "summary": review["summary"],
            "findings": [f for f in review["findings"] or [] if isinstance(f, dict)
                         and f.get("verdict") in ("contradicted", "unsupported")],
            "missing_hazards": review["missing_hazards"] or []}


def technology_review_input(cur, row: dict, previous: dict | None = None,
                            correct: bool = False, focus: str = "") -> dict:
    """A graph-review of a candidate technology: a first review; a review of a
    record changed since an earlier review, which checks what that review
    asked for; or a correcting review, which also returns the corrected
    fields (instruction of 2026-12-26: targeted correction, no repeated
    full-record research where one correction is needed)."""
    return _review_again_input(cur, "implementation", row, previous, correct, focus)


def _review_again_input(cur, kind: str, row: dict, previous: dict | None,
                        correct: bool, focus: str = "") -> dict:
    payload = graph.review_input(cur, kind, row)
    subject = "technology" if kind == "implementation" else "capability"
    if previous is None and not correct:
        return payload
    lead = ""
    if previous is not None:
        payload["previous_review"] = _review_ask(previous)
        lead = (f"Review {previous['id']} ({previous['recommendation']}, revision "
                f"{previous['revision']}) is in previous_review with the findings it did not "
                "confirm. ")
    if correct:
        payload["correct"] = True
        lead += ((f"Maintainer's request: {focus.strip()} " if focus.strip() else "")
                 + "Correct this record: put right what previous_review and the maintainer's "
                 "request find wrong or unsupported, from sources you retrieve. Change only "
                 "that and keep the rest word for word. Return review.correction with the "
                 "fields you changed, each whole (description: the full new text; "
                 + ("failure_modes: the full new list; comparison; external_dependencies), "
                    if kind == "implementation" else
                    "failure_modes: the full new list, with the hazards previous_review found "
                    "missing added and none a source supports taken out; "
                    "external_dependencies), drop_requires: the codes in record.requires that "
                    "the capability does not need, ")
                 + "withdraw: the ids of claims that are wrong, repeated or about the record "
                 f"rather than the {subject}, and note: what you changed and why. Each "
                 "confirmed finding is attached to the record and published as a cited "
                 "statement: "
                 + ("give what the page lacks (how it works, when to choose it, a "
                    "limitation, performance with its conditions) as confirmed findings with "
                    "attribute mechanism, comparison, failure_mode or performance, each claim a "
                    if kind == "implementation" else "word each claim as a ")
                 + f"plain sentence about the {subject} with its source URL and locator. "
                 "Where no source supports a claim, remove or qualify it; never invent one. "
                 "The recommendation is for the record as you corrected it; another run "
                 "checks your correction. ")
        payload["output_format"] = payload["output_format"].replace(
            '"supported_maturity": "E3"}',
            '"supported_maturity": "E3", "correction": {"description": "", '
            '"failure_modes": [""], '
            + ('"comparison": {}, "external_dependencies": [""], '
               if kind == "implementation" else
               '"external_dependencies": [""], "drop_requires": [""], ')
            + '"withdraw": [0], "note": ""}}')
    else:
        lead += ("The record was changed after it: check that each change it asked for was "
                 "made correctly, and anything the change touched. Do not research again "
                 "what it confirmed. ")
    payload["instructions"] = lead + payload["instructions"]
    return payload


def _corrections(cur, subject_id: int, kind: str = "implementation") -> int:
    cur.execute("SELECT count(*) AS n FROM jobs WHERE unit_key LIKE %s AND status = 'completed'",
                (f"{graph.REVIEW}:{kind}:{subject_id}:%:correct%",))
    return cur.fetchone()["n"]


def _rank_review(cur, stream, cap):
    """The next review of a candidate technology of the capability: a first
    review of one never reviewed; a review of one changed since its last
    review; or a correcting review of one whose review finds wrong what the
    review rule does not correct (held by _apply_technology_reviews), up to
    CORRECTION_LIMIT corrections, one for each review. Returned reviews are
    applied (_apply_technology_reviews, _apply_correction). A record whose
    review the rule applies, or that waits for the maintainer (_ready), gets
    nothing. For the packs workstream, only the technologies its packs
    realise."""
    cur.execute("SELECT * FROM implementations t WHERE t.capability_id = %s "
                "AND t.kind = 'technology' AND t.status = 'candidate' AND (NOT %s OR EXISTS ("
                "SELECT 1 FROM implementations d WHERE d.technology_id = t.id AND d.code LIKE %s "
                "AND d.status <> 'rejected')) ORDER BY t.id",
                (cap["id"], stream == "packs", research.PACK_PREFIX + "%"))
    for row in cur.fetchall():
        key = f"{graph.REVIEW}:implementation:{row['id']}:{row['revision']}"
        latest = graph.latest_review(cur, "implementation", row["id"])
        correct = False
        if latest is not None and latest["revision"] == row["revision"]:
            if (latest["recommendation"] != "revise"
                    or not _uncorrected(latest["findings"], latest["job_id"] is None)):
                continue
            if _corrections(cur, row["id"]) >= CORRECTION_LIMIT:
                continue
            key, correct = f"{key}:correct-{latest['id']}", True
        elif latest is not None and _ready(cur, row, latest):
            continue
        cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
        unit = cur.fetchone()
        if unit and unit["status"] == "queued":
            job = _rank_focus(cur, unit["id"], stream, cap)
            if job:
                return job
        if unit:
            continue
        payload = {**technology_review_input(cur, row, latest, correct),
                   **_rank_tag(stream, cap, graph.REVIEW in _paused_job_types())}
        job = _enqueue(cur, unit_key=key, job_type=graph.REVIEW, priority=graph.REVIEW_PRIORITY,
                       payload=json.loads(json.dumps(payload, default=str)))
        if job:
            return job
    return None


def _apply_correction(cur, job: dict, review: graph.GraphReview, stored: dict) -> dict:
    """A correcting review's changes, applied to the candidate technology or
    capability it corrected while the record is still the revision it read.
    The new revision is reviewed again by another run (_rank_review,
    _review_graph); the correcting review itself approves nothing. The record
    before, each statement it withdraws and each requirement it drops are
    kept in the update's payload."""
    payload = job["input"] or {}
    kind = payload.get("subject_type")
    table = {"implementation": "implementations", "capability": "capabilities"}.get(kind)
    if not payload.get("correct") or table is None:
        return {}
    changes = review.correction.changes() if review.correction else {}
    if kind == "capability":
        changes.pop("comparison", None)
    withdraw = review.correction.withdraw if review.correction else []
    drop = review.correction.drop_requires if review.correction and kind == "capability" else []
    if not changes and not withdraw and not drop:
        return {"correction": "none returned"}
    cur.execute(f"SELECT * FROM {table} WHERE id = %s FOR UPDATE", (payload.get("subject_id"),))
    row = cur.fetchone()
    if (row is None or row["status"] != "candidate"
            or (kind == "implementation" and row["kind"] != "technology")
            or row["revision"] != payload.get("revision")):
        return {"correction": "not applied: the record changed or was decided meanwhile"}
    withdrawn = []
    if withdraw:
        # The record's own statements only, as the job read them.
        cur.execute("SELECT * FROM graph_assessments WHERE id = ANY(%s) "
                    "AND subject_type = %s AND subject_id = %s "
                    "AND revision <= %s ORDER BY id", (withdraw, kind, row["id"], row["revision"]))
        withdrawn = [json.loads(json.dumps(a, default=str)) for a in cur.fetchall()]
    dropped = []
    if drop:
        cur.execute("SELECT d.*, c.code AS requires FROM capability_dependencies d "
                    "JOIN capabilities c ON c.id = d.requires_id WHERE d.capability_id = %s "
                    "AND d.status = 'active' AND c.code = ANY(%s) ORDER BY d.id", (row["id"], drop))
        dropped = [json.loads(json.dumps(d, default=str)) for d in cur.fetchall()]
    if not changes and not withdrawn and not dropped:
        return {"correction": "none returned"}
    cur.execute(
        "INSERT INTO graph_updates (origin, proposed_by, job_id, summary, payload, counts) "
        "VALUES ('applied-commons', %s, %s, %s, %s, %s) RETURNING id",
        (f"ac-research worker (graph-review job {job['id']}, correction)", job["id"],
         f"{row['code']}: corrected as review {stored.get('review')} found"[:500],
         Jsonb({"corrected": row["code"], "fields": sorted(changes),
                "note": review.correction.note, "before": {k: row[k] for k in changes},
                "withdrawn": withdrawn, **({"dropped_requires": dropped} if dropped else {})}),
         Jsonb({"corrected": 1, "withdrawn": len(withdrawn),
                **({"dropped_requires": len(dropped)} if dropped else {})})))
    update_id = cur.fetchone()["id"]
    if withdrawn:
        cur.execute("DELETE FROM graph_assessments WHERE id = ANY(%s)",
                    ([a["id"] for a in withdrawn],))
    sets = "".join(f"{k} = %s, " for k in changes)
    values = [v if k == "description" else Jsonb(v) for k, v in changes.items()]
    if dropped:
        cur.execute("UPDATE capability_dependencies SET status = 'rejected', update_id = %s, "
                    "revision = nextval('graph_revision') WHERE id = ANY(%s)",
                    (update_id, [d["id"] for d in dropped]))
    cur.execute(f"UPDATE {table} SET {sets}update_id = %s, updated_at = NOW(), "
                "revision = nextval('graph_revision') WHERE id = %s RETURNING revision",
                (*values, update_id, row["id"]))
    return {"correction": {"update": update_id, "fields": sorted(changes),
                           "withdrawn": [a["id"] for a in withdrawn],
                           **({"dropped_requires": [d["requires"] for d in dropped]}
                              if dropped else {}),
                           "revision": cur.fetchone()["revision"]}}


def _rank_enough(cur, capability_id=None, implementation_id=None) -> bool:
    """A subject needs no new question while it has RANK_MIN_FINDINGS
    findings, or a question about it is still open and not failed."""
    cur.execute(
        "SELECT (SELECT count(*) FROM findings f WHERE f.status NOT IN "
        "('superseded', 'disputed', 'rejected') AND (f.subject_capability_id = %(c)s "
        "OR f.subject_implementation_id = %(i)s)) AS findings, EXISTS (SELECT 1 FROM questions q "
        "WHERE q.status = 'open' AND (q.subject_capability_id = %(c)s "
        "OR q.subject_implementation_id = %(i)s) AND NOT EXISTS (SELECT 1 FROM jobs j "
        "WHERE j.unit_key = %(k)s || q.id AND j.status = 'failed')) AS asking",
        {"c": capability_id, "i": implementation_id, "k": f"{research.LITERATURE}:question:"})
    r = cur.fetchone()
    return r["asking"] or r["findings"] >= research.RANK_MIN_FINDINGS


def _rank_technology_question(cur, stream, cap):
    """A question on a technology of the capability, approved first; for the
    packs workstream, only the technologies its packs realise."""
    cur.execute("SELECT t.id, t.code, t.name FROM implementations t WHERE t.capability_id = %s "
                "AND t.kind = 'technology' AND t.status <> 'rejected' AND (NOT %s OR EXISTS ("
                "SELECT 1 FROM implementations d WHERE d.technology_id = t.id AND d.code LIKE %s "
                "AND d.status <> 'rejected')) ORDER BY t.status = 'approved' DESC, t.id",
                (cap["id"], stream == "packs", research.PACK_PREFIX + "%"))
    for tech in cur.fetchall():
        if _rank_enough(cur, implementation_id=tech["id"]):
            continue
        job = _rank_question(cur, stream, cap, "technology", tech)
        if job:
            return job
    return None


def _rank_capability_question(cur, stream, cap):
    if _locked(cur) or _rank_enough(cur, capability_id=cap["id"]):
        return None
    return _rank_question(cur, stream, cap, "capability", None)


def _rank_pack_question(cur, stream, cap):
    cur.execute("SELECT d.id, d.code, d.name, COALESCE(t.name, %s) AS technology "
                "FROM implementations d LEFT JOIN implementations t ON t.id = d.technology_id "
                "WHERE d.capability_id = %s "
                "AND d.code LIKE %s AND d.status <> 'rejected' ORDER BY d.code",
                (cap["name"], cap["id"], research.PACK_PREFIX + "%"))
    for design in cur.fetchall():
        job = _rank_question(cur, stream, cap, "pack", design)
        if job:
            return job
    return None


def _rank_question(cur, stream, cap, template, subject):
    """Ask a question from the template once, about the subject (a technology
    or design row) or the capability, and queue its literature job. Economics
    asks about the technology the capability's packs realise, else its first
    approved technology, else the capability."""
    if template == "economics" and subject is None:
        cur.execute("SELECT t.id, t.code, t.name FROM implementations t WHERE t.capability_id = %s "
                    "AND t.kind = 'technology' AND t.status <> 'rejected' "
                    "AND (t.status = 'approved' OR EXISTS (SELECT 1 FROM implementations d "
                    "WHERE d.technology_id = t.id AND d.code LIKE %s AND d.status <> 'rejected')) "
                    "ORDER BY EXISTS (SELECT 1 FROM implementations d WHERE d.technology_id = t.id "
                    "AND d.code LIKE %s AND d.status <> 'rejected') DESC, t.id LIMIT 1",
                    (cap["id"], research.PACK_PREFIX + "%", research.PACK_PREFIX + "%"))
        subject = cur.fetchone()
    text = research.RANK_QUESTIONS[template].format(
        name=(subject or cap)["name"], technology=(subject or {}).get("technology", ""))
    cur.execute("SELECT 1 FROM questions WHERE question = %s", (text,))
    if cur.fetchone():
        return None
    impl = subject["id"] if subject else None
    cur.execute("INSERT INTO questions (question, status, priority, subject_capability_id, "
                "subject_implementation_id) VALUES (%s, 'open', %s, %s, %s) RETURNING id",
                (text, research.RANK_PRIORITY, None if impl else cap["id"], impl))
    qid = cur.fetchone()["id"]
    question = {"id": qid, "question": text, "project_id": None, "project_code": None,
                "subject": _subject_brief(cur, None if impl else cap["id"], impl)}
    return _enqueue(cur, unit_key=f"{research.LITERATURE}:question:{qid}",
                    job_type=research.LITERATURE, priority=research.RANK_PRIORITY,
                    payload={**research.literature_input(question),
                             **_rank_tag(stream, cap, research.LITERATURE in _paused_job_types())},
                    question_id=qid)


def _ready_for_engineering(cur) -> list:
    """Approved technologies with supported field evidence (E3 or more) and
    an approved design, under a capability that is worked on (_WORKED), that
    no AC build pack realises yet. Whether engineering starts is the
    maintainer's decision."""
    cur.execute(
        "SELECT t.id, t.code, c.code AS capability FROM implementations t "
        "JOIN capabilities c ON c.id = t.capability_id AND c.status = 'approved' "
        "WHERE t.kind = 'technology' AND t.status = 'approved' "
        f"AND EXISTS (SELECT 1 FROM {_WORKED_JOIN} WHERE s.capability_id = c.id AND {_WORKED}) "
        "AND EXISTS (SELECT 1 FROM implementations d WHERE d.technology_id = t.id AND d.status = 'approved') "
        "AND NOT EXISTS (SELECT 1 FROM implementations d WHERE d.technology_id = t.id AND d.code LIKE %s "
        "AND d.status <> 'rejected') ORDER BY c.code, t.code", (research.PACK_PREFIX + "%",))
    rows = cur.fetchall()
    supported = graph._supported(cur, [r["id"] for r in rows])
    return [{"technology": r["code"], "capability": r["capability"],
             "supported_maturity": f"E{supported[r['id']]}"}
            for r in rows if supported.get(r["id"], 0) >= 3]


def _decide(cur, project_id, decision, rationale, author) -> None:
    cur.execute(
        """
        INSERT INTO decisions (project_id, decision, rationale, author, policy_revision)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (project_id, decision, rationale[:2000], author, research.POLICY_REVISION),
    )


def _has_decision(cur, project_id, decision) -> bool:
    cur.execute("SELECT 1 FROM decisions WHERE project_id = %s AND decision = %s",
                (project_id, decision))
    return cur.fetchone() is not None


def _apply_steers(cur) -> list:
    """Maintainer overrides first (policy section 4d). Idempotent: a park
    steer acts on a project that is not parked yet, a build steer on one
    without a build decision."""
    cur.execute(
        "SELECT id, status, steer, steer_note FROM projects "
        "WHERE steer IS NOT NULL ORDER BY steered_at, id"
    )
    applied = []
    for p in cur.fetchall():
        note = f"maintainer steer: {p['steer']}" + (
            f" ({p['steer_note']})" if p["steer_note"] else "")
        if p["steer"] == "release":
            # One-shot: a released project that is parked again stays parked.
            cur.execute("UPDATE projects SET steer = NULL, steer_note = NULL WHERE id = %s",
                        (p["id"],))
            if p["status"] != "parked":
                continue
            cur.execute("UPDATE projects SET status = 'candidate' WHERE id = %s", (p["id"],))
            _decide(cur, p["id"], "release", note, research.STEER_AUTHOR)
        elif p["steer"] == "park" and p["status"] in ("candidate", "active", "paused"):
            cur.execute("UPDATE projects SET status = 'parked' WHERE id = %s", (p["id"],))
            _decide(cur, p["id"], "park", note, research.STEER_AUTHOR)
        elif p["steer"] == "build" and not _has_decision(cur, p["id"], "build"):
            cur.execute("UPDATE projects SET status = 'active' WHERE id = %s", (p["id"],))
            _decide(cur, p["id"], "build", note, research.STEER_AUTHOR)
        else:
            continue
        applied.append({"project_id": p["id"], "steer": p["steer"]})
    return applied


def _apply_priorities(cur) -> list:
    """Maintainer priorities (policy section 4d). A focused discovery with
    pick, once every candidate it found is assessed (or its assessment
    failed for good), makes its best-scoring one a priority, once. A
    priority candidate with an assessment is admitted, outside the slot
    limit and the admission threshold; research and review still decide
    whether it is built."""
    applied = []
    cur.execute(
        """
        SELECT j.id, j.input->'maintainer_focus'->>'focus' AS focus,
               (SELECT p.id FROM projects p JOIN assessments a ON a.project_id = p.id
                WHERE p.discovered_by_job = j.id AND p.status = 'candidate'
                ORDER BY a.composite DESC, p.id LIMIT 1) AS best
        FROM jobs j
        WHERE j.job_type = %s AND j.status = 'completed'
          AND (j.input->'maintainer_focus'->>'pick')::boolean
          AND NOT EXISTS (SELECT 1 FROM projects p WHERE p.discovered_by_job = j.id
                          AND p.prioritised_at IS NOT NULL)
          AND NOT EXISTS (
              SELECT 1 FROM projects p
              WHERE p.discovered_by_job = j.id
                AND NOT EXISTS (SELECT 1 FROM assessments a WHERE a.project_id = p.id)
                AND NOT EXISTS (SELECT 1 FROM jobs aj
                                WHERE aj.unit_key = %s || p.id AND aj.status = 'failed'))
        ORDER BY j.id
        """,
        (research.DISCOVERY, f"{research.ASSESSMENT}:project:"),
    )
    for row in cur.fetchall():
        if row["best"] is None:
            continue
        cur.execute(
            "UPDATE projects SET priority = TRUE, prioritised_at = NOW(), "
            "priority_note = %s WHERE id = %s",
            (f"best assessed candidate of the maintainer's discovery: {row['focus']}"[:2000],
             row["best"]))
        applied.append({"project_id": row["best"], "picked_by_job": row["id"]})
    cur.execute(
        """
        SELECT p.id, p.priority_note FROM projects p
        WHERE p.priority AND p.status = 'candidate'
          AND EXISTS (SELECT 1 FROM assessments a WHERE a.project_id = p.id
                      AND """ + _SINCE_RELEASE.format(t="a") + """)
        ORDER BY p.prioritised_at, p.id
        """
    )
    for p in cur.fetchall():
        cur.execute("UPDATE projects SET status = 'active' WHERE id = %s", (p["id"],))
        cur.execute("UPDATE questions SET status = 'open' "
                    "WHERE project_id = %s AND status = 'candidate'", (p["id"],))
        _decide(cur, p["id"], "admit",
                "maintainer priority" + (f" ({p['priority_note']})" if p["priority_note"] else ""),
                research.PRIORITY_AUTHOR)
        applied.append({"project_id": p["id"], "admitted": True})
    return applied


def _dossier(cur, project_id) -> dict:
    """What a review or build pack job needs to know about a project."""
    cur.execute(
        """
        SELECT p.id, p.code, p.name, p.summary, p.source_uris, p.category_id,
               p.maslow_level AS layer, c.name AS category
        FROM projects p LEFT JOIN need_categories c ON c.id = p.category_id
        WHERE p.id = %s
        """,
        (project_id,),
    )
    p = cur.fetchone()
    cur.execute(
        "SELECT scores, requirements, rationale FROM assessments "
        "WHERE project_id = %s ORDER BY created_at DESC, id DESC LIMIT 1",
        (project_id,),
    )
    assessment = cur.fetchone()
    cur.execute(
        "SELECT finding, confidence FROM findings WHERE project_id = %s "
        "ORDER BY confidence DESC NULLS LAST, id LIMIT 80",
        (project_id,),
    )
    findings = [{"finding": f["finding"][:600], "confidence": f["confidence"]}
                for f in cur.fetchall()]
    cur.execute(
        "SELECT DISTINCT source_uri FROM evidence WHERE project_id = %s "
        "AND source_uri IS NOT NULL LIMIT 60",
        (project_id,),
    )
    sources = list(dict.fromkeys(
        list(p["source_uris"] or []) + [r["source_uri"] for r in cur.fetchall()]))[:60]
    cur.execute(
        "SELECT fit, gaps FROM reviews WHERE project_id = %s ORDER BY id",
        (project_id,),
    )
    reviews = cur.fetchall()
    # A design is judged against its capability and the maps that use it;
    # the need brief is history, kept only for a project with no design.
    design = _project_design(cur, project_id)
    capability = research.capability_context(
        design, _capability_maps(cur, design["code"]),
        {"code": design["technology"], "name": design["technology_name"]}) if design else None
    served = _served(cur, project_id)
    return {
        "id": p["id"], "code": p["code"], "name": p["name"],
        "summary": p["summary"] or "", "category": p["category"] or "",
        "serves": served["serves"],
        "layer": served["layer"] if served["layer"] is not None else p["layer"],
        "capability": capability,
        "brief": None if capability or not p["category_id"] else _latest_brief(cur, p["category_id"]),
        "assessment": assessment or {},
        "findings": findings, "sources": sources,
        "earlier_gaps": [g for r in reviews for g in r["gaps"]][:20],
        "fit": reviews[-1]["fit"] if reviews else "",
    }


def _review_projects(cur, budget: int) -> list:
    """Stage 5: go/no-go review (policy section 4b) of each active project
    whose research questions are settled (answered, parked, or whose
    research job failed for good) and that has no build decision yet."""
    cur.execute(
        """
        SELECT p.id, """ + _RELEASE + """ AS released,
               (SELECT count(*) FROM reviews r WHERE r.project_id = p.id
                AND """ + _SINCE_RELEASE.format(t="r") + """) AS done
        FROM projects p
        WHERE p.status = 'active'
          AND NOT EXISTS (SELECT 1 FROM decisions d
                          WHERE d.project_id = p.id AND d.decision = 'build'
                          AND """ + _SINCE_RELEASE.format(t="d") + """)
          AND NOT EXISTS (
              SELECT 1 FROM questions q
              WHERE q.project_id = p.id AND q.status = 'open'
                AND NOT EXISTS (SELECT 1 FROM jobs j
                                WHERE j.unit_key = 'literature-collection:question:' || q.id
                                  AND j.status = 'failed'))
        ORDER BY p.priority DESC, p.score DESC NULLS LAST, p.id
        """
    )
    created = []
    for row in cur.fetchall():
        if len(created) >= budget:
            break
        number = row["done"] + 1
        if number > research.MAX_REVIEWS:
            continue  # the last review always decides build or park
        key = f"{research.REVIEW}:project:{row['id']}:{number}" + (
            f":release:{row['released']}" if row["released"] else "")
        cur.execute("SELECT status FROM jobs WHERE unit_key = %s", (key,))
        existing = cur.fetchone()
        if existing:
            if existing["status"] == "failed":
                cur.execute("UPDATE projects SET status = 'parked' WHERE id = %s",
                            (row["id"],))
                _decide(cur, row["id"], "park",
                        f"review {number} failed three times; steer 'build' to "
                        "override", research.REVIEW_AUTHOR)
            continue
        job = _enqueue(cur, unit_key=key, job_type=research.REVIEW, priority=0.85,
                       payload=research.review_input(_dossier(cur, row["id"]), number),
                       project_id=row["id"])
        if job:
            created.append(job)
    return created


def _build_packs(cur, budget: int) -> list:
    """Stage 6: one build-pack job per section for each active project
    with a build decision (policy section 4c)."""
    cur.execute(
        """
        SELECT p.id FROM projects p
        WHERE p.status = 'active'
          AND EXISTS (SELECT 1 FROM decisions d
                      WHERE d.project_id = p.id AND d.decision = 'build')
        ORDER BY p.priority DESC, p.score DESC NULLS LAST, p.id
        """
    )
    created = []
    for row in cur.fetchall():
        dossier = None
        for section in research.BUILD_SECTIONS:
            if len(created) >= budget:
                return created
            key = f"{research.BUILD_PACK}:project:{row['id']}:{section}"
            if _unit_exists(cur, key):
                continue
            dossier = dossier or _dossier(cur, row["id"])
            job = _enqueue(cur, unit_key=key, job_type=research.BUILD_PACK,
                           priority=0.9,
                           payload=research.build_input(dossier, section),
                           project_id=row["id"])
            if job:
                created.append(job)
    return created


def _complete_builds(cur) -> list:
    """Stage 7: a project whose build pack sections have all finished
    (completed, or failed for good) is complete; its slot frees up."""
    sections = list(research.BUILD_SECTIONS)
    cur.execute(
        """
        SELECT p.id,
               count(*) FILTER (WHERE j.status = 'completed') AS completed,
               count(*) FILTER (WHERE j.status = 'failed') AS failed
        FROM projects p
        JOIN jobs j ON j.project_id = p.id AND j.job_type = %s
                    AND COALESCE(j.input->>'format', '') <> %s
        WHERE p.status = 'active'
        GROUP BY p.id
        HAVING count(*) FILTER (WHERE j.status IN ('completed', 'failed')) = %s
        """,
        (research.BUILD_PACK, packs.DRAFT_FORMAT, len(sections)),
    )
    done = []
    for row in cur.fetchall():
        cur.execute("UPDATE projects SET status = 'completed' WHERE id = %s", (row["id"],))
        _decide(cur, row["id"], "complete",
                f"build pack finished: {row['completed']} of {len(sections)} "
                f"sections completed, {row['failed']} failed",
                research.REVIEW_AUTHOR)
        done.append({"project_id": row["id"], "failed_sections": row["failed"]})
    return done


@app.post("/backlog/discover")
def discover_backlog(item: BacklogDiscover):
    """Advance the autonomous research pipeline by one bounded step.

    0. steers: apply maintainer overrides (build / park), then maintainer
       priorities (admitted once assessed, jobs claimed first);
    1. briefs: one need-brief job per focus-layer need category per
       refresh period;
    2. discovery: one candidate-discovery job per briefed category per
       period;
    3. assessment: one candidate-assessment job per new candidate, judged
       against its category's brief;
    4. admission: admit the best-scoring candidates under rubric v1, up to
       the active-project limit, opening their questions;
    5. literature: one literature-collection job per open question of an
       active project;
    6. review: a go/no-go project-review once an active project's
       questions are settled (build, continue with new questions, or park);
    7. build: one build-pack job per section for projects with a build
       decision, and completion once every section has finished;
    8. modular set (stage 2, section 4e): monthly standards synthesis;
       module synthesis per domain once standards are approved; system
       design per scenario after the month's modules; the roadmap after the
       month's systems;
    9. relations: a project-relations job over the catalogue each month
       and each time enough new projects have been assessed (section 4f);
    10. progress: a need-progress job per briefed need when what could meet
       it changes, at most weekly (section 4h);
    11. safety: a safety-review of each completed build pack, again when
       it changes (section 4i);
    12. audit: a catalogue-audit job each month, listing gaps against
       reference lists for the maintainer to act on or ignore (section 4j).
    13. graph reviews: an independent graph-review of each safety-critical
       or medical capability graph candidate, again when it changes
       (section 4k).
    14. library backlog: each design in the production library's
       design-audit backlog enters the catalogue as a maintainer priority,
       linked to its design (section 4l);
    15. library research: library-research jobs on open library tasks,
       at most library.MONTHLY_QUOTA a month (section 4l);
    16. retries: a failed review or verification job gets one second
       round of attempts, RETRY_AFTER_HOURS after it failed;
    17. technology reviews (maintainer 2026-12-20): a candidate technology's
       returned graph-review applied under the technology review rule
       (_apply_technology_reviews);
    18. capability ranking (maintainer 2026-12-20): when the claimable
       queue runs low, the next stage of work on the best-ranked
       capabilities, shared by the maintainer's workstream allocation
       (_advance_capabilities).
    19. articles (maintainer 2026-12-27): the article pilot (_queue_articles).

    Job types in _paused_job_types() are not enqueued (Rev 2.0 focus),
    unless the maintainer focuses them, directly or through the ranking step.

    Every job carries a stable unit key, so repeated runs never enqueue the
    same unit twice; completed or failed units are not re-enqueued. Topics
    come only from the needs taxonomy and from what earlier steps found.
    """
    with db() as conn:
        with conn.cursor() as cur:
            steered = _apply_steers(cur)
            prioritised = _apply_priorities(cur)
            briefs = _brief_needs(cur, item.limit)
            discovered = _discover_candidates(cur, item.limit)
            assessed = _assess_candidates(cur, item.limit)
            admitted = _admit(cur)
            literature = _collect_literature(cur, item.limit)
            reviews = _review_projects(cur, item.limit)
            builds = _build_packs(cur, item.limit)
            completed = _complete_builds(cur)
            modular_set = _modular_set(cur, item.limit)
            relations = _relate_projects(cur)
            progress = _track_progress(cur, item.limit)
            safety = _review_safety(cur, item.limit)
            audited = _audit_catalogue(cur)
            graph_reviews = _review_graph(cur, item.limit)
            library_backlog = _library_backlog(cur)
            library_jobs = _research_library(cur, item.limit)
            retried = _retry_failed(cur)
            applied = _apply_technology_reviews(cur, item.limit)
            ranked = _advance_capabilities(cur, item.limit)
            articles_queued = _queue_articles(cur)
            ready = _ready_for_engineering(cur)
            starved = _starved(cur)
        conn.commit()
    return {
        "steered": steered,
        "prioritised": prioritised,
        "briefs": briefs,
        "discovery": discovered,
        "assessment": assessed,
        "admitted": admitted,
        "created": literature,
        "reviews": reviews,
        "builds": builds,
        "completed": completed,
        "modular": modular_set,
        "relations": relations,
        "progress": progress,
        "safety": safety,
        "audit": audited,
        "graph_reviews": graph_reviews,
        "library_backlog": library_backlog,
        "library_research": library_jobs,
        "retried": retried,
        "technology_reviews": applied,
        "ranked": ranked,
        "articles": articles_queued,
        "ready_for_engineering": ready,
        "starved": starved,
        "paused": sorted(_paused_job_types()),
    }


# ---------------------------------------------------------------------------
# Project relations (policy section 4f)
# ---------------------------------------------------------------------------


def _relate_projects(cur, month: str | None = None) -> list:
    """A project-relations job each month, and again each time another
    RELATIONS_STEP projects have been assessed."""
    cur.execute("SELECT count(DISTINCT project_id) AS n FROM assessments")
    assessed = cur.fetchone()["n"]
    if assessed < research.RELATIONS_MIN_ASSESSED:
        return []
    key = (f"{research.RELATIONS}:{month or modular.month()}:"
           f"{assessed // research.RELATIONS_STEP}")
    if _unit_exists(cur, key):
        return []
    cur.execute(
        """
        SELECT DISTINCT ON (p.id) p.id, p.code, p.name, p.summary, p.serves, p.score,
               c.name AS category, COALESCE(c.track, 'need') AS track
        FROM projects p JOIN assessments a ON a.project_id = p.id
        LEFT JOIN need_categories c ON c.id = p.category_id
        WHERE p.status <> 'merged'
        ORDER BY p.id
        """
    )
    rows = sorted(cur.fetchall(), key=lambda r: -(r["score"] or 0))
    projects = [{"code": r["code"], "name": r["name"], "category": r["category"],
                 "track": r["track"], "summary": _clip(r["summary"], 240),
                 **({"serves": r["serves"]} if r["track"] == research.DOMAIN else {})}
                for r in rows[:research.RELATIONS_MAX_PROJECTS]]
    cur.execute("SELECT pa.code AS a, pb.code AS b, r.kind FROM project_relations r "
                "JOIN projects pa ON pa.id = r.a JOIN projects pb ON pb.id = r.b "
                "ORDER BY r.id")
    existing = cur.fetchall()
    job = _enqueue(cur, unit_key=key, job_type=research.RELATIONS,
                   priority=research.RELATIONS_PRIORITY,
                   payload=research.relations_input(projects, existing))
    return [job] if job else []


def _store_relations(cur, job, result) -> dict:
    """Relations between known projects; an alternative is stored once
    (a < b). A relation found again gets the newer reason."""
    cur.execute("SELECT id, code FROM projects")
    ids = {r["code"]: r["id"] for r in cur.fetchall()}
    stored = skipped = 0
    for rel in result.relations:
        a, b = ids.get(rel.a), ids.get(rel.b)
        if a is None or b is None or a == b:
            skipped += 1
            continue
        if rel.kind == "alternative" and a > b:
            a, b = b, a
        cur.execute(
            """
            INSERT INTO project_relations (a, b, kind, why, job_id)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (a, b, kind) DO UPDATE SET
                why = EXCLUDED.why, job_id = EXCLUDED.job_id, updated_at = NOW()
            """,
            (a, b, rel.kind, rel.why, job["id"]),
        )
        stored += 1
    return {"relations": stored, "skipped": skipped}


@app.get("/relations")
def relations():
    """Relations between catalogue projects, for linking them (the wiki)."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.id, r.a, pa.code AS a_code, pa.name AS a_name,
                       r.b, pb.code AS b_code, pb.name AS b_name,
                       r.kind, r.why, r.updated_at
                FROM project_relations r
                JOIN projects pa ON pa.id = r.a JOIN projects pb ON pb.id = r.b
                ORDER BY r.a, r.b, r.kind
                """
            )
            return cur.fetchall()


def _need_status(solved_at, requirements) -> str:
    """A need's status: the maintainer's mark, else its weakest requirement."""
    if solved_at:
        return research.SOLVED
    levels = [r.get("level") for r in requirements or [] if r.get("level") in research.LEVELS]
    if not levels:
        return research.STATUS["none"]
    return research.STATUS[min(levels, key=research.LEVELS.index)]


@app.get("/categories")
def categories():
    """Every need category, briefed or not, with its latest brief (or
    null), whether discovery covers it (``focus``), and its progress
    towards done (section 4h): the latest requirement levels, ``status``
    and the maintainer's ``solved_at``. The wiki's browse tree."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id, c.layer, c.name, c.scope, COALESCE(c.track, 'need') AS track,
                       COALESCE(c.track = 'need' AND c.layer = ANY(%s), FALSE) AS focus,
                       b.brief, b.created_at AS brief_at, c.solved_at, c.solved_note,
                       g.requirements AS progress, g.summary AS progress_summary,
                       g.created_at AS progress_at
                FROM need_categories c
                LEFT JOIN LATERAL (
                    SELECT brief, created_at FROM need_briefs WHERE category_id = c.id
                    ORDER BY created_at DESC, id DESC LIMIT 1) b ON TRUE
                LEFT JOIN LATERAL (
                    SELECT requirements, summary, created_at FROM need_progress
                    WHERE category_id = c.id ORDER BY created_at DESC, id DESC LIMIT 1) g ON TRUE
                WHERE COALESCE(c.track, 'need') <> 'retired'
                ORDER BY (COALESCE(c.track, 'need') <> 'need'), c.layer NULLS LAST, c.name
                """,
                (list(research.DISCOVERY_LAYERS),),
            )
            rows = cur.fetchall()
    for row in rows:
        row["status"] = _need_status(row["solved_at"], row["progress"])
    return rows


@app.post("/categories/{category_id}/solved", dependencies=MAINTAINER)
def mark_solved(category_id: int, item: Solved):
    """The maintainer marks a need substantially solved (or not). Marking
    needs at least one requirement met by a module tested in the real
    world (section 4h)."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM need_categories WHERE id = %s", (category_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="no such category")
            if item.solved:
                cur.execute("SELECT requirements FROM need_progress WHERE category_id = %s "
                            "ORDER BY created_at DESC, id DESC LIMIT 1", (category_id,))
                row = cur.fetchone()
                if not row or not any(r.get("level") == "field-tested"
                                      for r in row["requirements"]):
                    raise HTTPException(status_code=409, detail=(
                        "nothing field-tested yet: a need is done when modules tested "
                        "in the real world substantially solve it"))
            cur.execute(
                "UPDATE need_categories SET solved_at = CASE WHEN %s THEN NOW() END, "
                "solved_note = %s WHERE id = %s RETURNING id, solved_at",
                (item.solved, item.note or None, category_id))
            result = cur.fetchone()
        conn.commit()
    return result


@app.post("/categories/{category_id}/discover")
def discover_focus(category_id: int, item: FocusedDiscovery):
    """A candidate-discovery job the maintainer asks for, focused on one
    topic in a category and claimed ahead of the queue (section 4d). Asking
    again for the same topic returns the existing job."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, layer, name, scope, track FROM need_categories "
                        "WHERE id = %s", (category_id,))
            category = cur.fetchone()
            if category is None:
                raise HTTPException(status_code=404, detail="no such category")
            key = f"{research.DISCOVERY}:maintainer:{category_id}:{research.slug(item.focus)}"
            known = _known_names(cur, category_id)
            payload = research.discovery_input(category, known,
                                               _latest_brief(cur, category_id))
            payload = {"category_id": category_id, **payload,
                       "maintainer_focus": {"focus": item.focus, "note": item.note,
                                            "pick": item.pick},
                       "instructions": (f"Focus this search on a topic the maintainer "
                                        f"asked for: {item.focus}. " + payload["instructions"])}
            job = _enqueue(cur, unit_key=key, job_type=research.DISCOVERY,
                           priority=1.0, payload=payload)
            if job is None:
                cur.execute("SELECT id, job_type, unit_key, priority, status FROM jobs "
                            "WHERE unit_key = %s", (key,))
                job = cur.fetchone()
        conn.commit()
    return job


# ---------------------------------------------------------------------------
# Progress towards done per need (policy section 4h)
# ---------------------------------------------------------------------------


def _progress_facts(cur, category) -> tuple[list, list, list]:
    """What could meet a need: its screened projects and the technical-domain
    projects serving it, the modules of its domain, and the systems using them."""
    cur.execute(
        f"""
        SELECT p.id, p.code, p.name, p.status, {_STAGE_SQL} AS stage, p.summary,
               COALESCE(sc.licence_class, 'unchecked') AS licence_class,
               (SELECT r.fit FROM reviews r WHERE r.project_id = p.id
                ORDER BY r.id DESC LIMIT 1) AS fit
        FROM projects p
        LEFT JOIN LATERAL (SELECT licence_class FROM source_checks WHERE project_id = p.id
                           ORDER BY checked_at DESC, id DESC LIMIT 1) sc ON TRUE
        WHERE (p.category_id = %s OR p.serves ? %s OR EXISTS (
                   SELECT 1 FROM project_categories pc
                   WHERE pc.project_id = p.id AND pc.category_id = %s))
          AND p.status <> 'merged'
          AND EXISTS (SELECT 1 FROM assessments a WHERE a.project_id = p.id)
        ORDER BY p.score DESC NULLS LAST, p.id LIMIT 60
        """,
        (category["id"], category["name"], category["id"]),
    )
    projects = [{"code": r["code"], "name": r["name"], "stage": r["stage"],
                 "build_pack_complete": r["status"] == "completed",
                 "licence_class": r["licence_class"], "summary": _clip(r["summary"], 300),
                 **({"fit": _clip(r["fit"], 400)} if r["fit"] else {})}
                for r in cur.fetchall()]
    cur.execute("SELECT code, name, maturity, spec FROM modules "
                "WHERE domain = %s OR spec->'domains' ? %s ORDER BY code",
                (category["name"], category["name"]))
    modules = [{"code": r["code"], "name": r["name"], "maturity": r["maturity"],
                "purpose": _clip(r["spec"].get("purpose"), 300)} for r in cur.fetchall()]
    codes = {m["code"] for m in modules}
    cur.execute("SELECT code, name, scenario, modules, spec FROM systems ORDER BY code")
    systems = [{"code": r["code"], "name": r["name"], "scenario": r["scenario"],
                "purpose": _clip(r["spec"].get("purpose"), 300)}
               for r in cur.fetchall()
               if codes & {m.get("module") for m in r["modules"]}]
    return projects, modules, systems


def _track_progress(cur, budget: int) -> list:
    """A need-progress job per briefed focus need when what could meet it
    has changed, at most every PROGRESS_MIN_DAYS days per need."""
    created = []
    for category in _focus_categories(cur):
        if len(created) >= budget:
            break
        cur.execute("SELECT id, brief FROM need_briefs WHERE category_id = %s "
                    "ORDER BY created_at DESC, id DESC LIMIT 1", (category["id"],))
        brief = cur.fetchone()
        if not brief:
            continue
        projects, modules, systems = _progress_facts(cur, category)
        if not projects:
            continue
        fingerprint = modular.spec_hash(json.dumps(
            [brief["id"], [(p["code"], p["stage"], p["licence_class"]) for p in projects],
             [(m["code"], m["maturity"]) for m in modules], [s["code"] for s in systems]],
            sort_keys=True))
        key = f"{research.PROGRESS}:{category['id']}:{fingerprint}"
        payload = {"category_id": category["id"],
                   **research.progress_input(category, brief["brief"].get("requirements") or [],
                                             projects, modules, systems)}
        # One waiting job per need: a change refreshes the oldest waiting
        # job (keeping its age) rather than queuing another beside it.
        cur.execute("SELECT id, unit_key FROM jobs WHERE job_type = %s AND status = 'queued' "
                    "AND input->>'category_id' = %s ORDER BY created_at, id",
                    (research.PROGRESS, str(category["id"])))
        waiting = cur.fetchall()
        if waiting:
            if len(waiting) > 1:
                cur.execute("DELETE FROM jobs WHERE id = ANY(%s)",
                            ([w["id"] for w in waiting[1:]],))
            if waiting[0]["unit_key"] == key:
                continue
            if _unit_exists(cur, key):  # this state was already assessed
                cur.execute("DELETE FROM jobs WHERE id = %s", (waiting[0]["id"],))
            else:
                cur.execute("UPDATE jobs SET unit_key = %s, input = %s WHERE id = %s",
                            (key, Jsonb(payload), waiting[0]["id"]))
            continue
        if _unit_exists(cur, key):
            continue
        cur.execute("SELECT 1 FROM jobs WHERE job_type = %s AND input->>'category_id' = %s "
                    "AND created_at > NOW() - make_interval(days => %s) LIMIT 1",
                    (research.PROGRESS, str(category["id"]), research.PROGRESS_MIN_DAYS))
        if cur.fetchone():
            continue
        job = _enqueue(cur, unit_key=key, job_type=research.PROGRESS,
                       priority=research.PROGRESS_PRIORITY, payload=payload)
        if job:
            created.append(job)
    return created


def _level_cap(kind: str, fact: dict) -> str:
    """The highest level the records support for one reference."""
    if kind == "module":
        return "field-tested" if fact["maturity"] == "tested" else "designed"
    if kind == "system":
        return "designed"
    if fact["status"] == "completed" and fact["licence_class"] in ("open", "share-alike"):
        return "documented"
    return "candidate"


def _store_progress(cur, job, result, summary: str) -> dict:
    """Record a need's requirement levels, each lowered to what the
    records support; references to unknown codes are dropped."""
    inp = job["input"] or {}
    texts = {r["requirement"]: r["text"] for r in inp.get("requirements") or []}
    cur.execute(
        """
        SELECT p.code, p.status, COALESCE(sc.licence_class, 'unchecked') AS licence_class
        FROM projects p
        LEFT JOIN LATERAL (SELECT licence_class FROM source_checks WHERE project_id = p.id
                           ORDER BY checked_at DESC, id DESC LIMIT 1) sc ON TRUE
        """
    )
    facts = {r["code"]: ("project", r) for r in cur.fetchall()}
    cur.execute("SELECT code, maturity FROM modules")
    facts.update({r["code"]: ("module", r) for r in cur.fetchall()})
    cur.execute("SELECT code FROM systems")
    facts.update({r["code"]: ("system", r) for r in cur.fetchall()})
    order = research.LEVELS.index
    out, lowered = [], 0
    for item in result.progress:
        if item.requirement not in texts:
            continue
        met_by = [{"code": m.code, "kind": facts[m.code][0], "how": m.how}
                  for m in item.met_by if m.code in facts]
        cap = max((_level_cap(*facts[m["code"]]) for m in met_by), key=order, default="none")
        level = min(item.level, cap, key=order)
        lowered += level != item.level
        out.append({"requirement": item.requirement, "text": texts[item.requirement],
                    "level": level, "claimed": item.level, "met_by": met_by, "gap": item.gap})
    out.sort(key=lambda r: r["requirement"])
    cur.execute("INSERT INTO need_progress (category_id, requirements, summary, job_id) "
                "VALUES (%s, %s, %s, %s)",
                (inp["category_id"], Jsonb(out), _clip(summary, 3000), job["id"]))
    return {"requirements": len(out), "lowered": lowered}


# ---------------------------------------------------------------------------
# Build pack safety review (policy section 4i)
# ---------------------------------------------------------------------------

#: A build pack larger than this goes to the reviewer as a digest.
SAFETY_MAX_CHARS = 40_000


def _review_safety(cur, budget: int) -> list:
    """A safety-review of each completed build pack, and again whenever
    any of its sections is rewritten."""
    cur.execute(
        """
        SELECT p.id, p.name, p.summary, p.climates,
               (SELECT string_agg(b.id::text, ',' ORDER BY b.id) FROM build_packs b
                WHERE b.project_id = p.id) AS sections
        FROM projects p WHERE p.status = 'completed' ORDER BY p.id
        """
    )
    created = []
    for project in cur.fetchall():
        if len(created) >= budget:
            break
        fingerprint = modular.spec_hash(project["sections"] or "")
        key = f"{research.SAFETY}:{project['id']}:{fingerprint}"
        if _unit_exists(cur, key):
            continue
        cur.execute("SELECT DISTINCT ON (section) section, content FROM build_packs "
                    "WHERE project_id = %s ORDER BY section, created_at DESC, id DESC",
                    (project["id"],))
        build = {r["section"]: r["content"] for r in cur.fetchall()}
        if len(json.dumps(build, default=str)) > SAFETY_MAX_CHARS:
            build = {**_build_digest(cur, project["id"]),
                     **({"test": build["test"]} if "test" in build else {})}
        job = _enqueue(cur, unit_key=key, job_type=research.SAFETY,
                       priority=research.SAFETY_PRIORITY, project_id=project["id"],
                       payload={"fingerprint": fingerprint,
                                **research.safety_input(project, build)})
        if job:
            created.append(job)
    return created


def _store_safety(cur, job, result) -> dict:
    s = result.safety
    cur.execute(
        "INSERT INTO safety_reviews (project_id, verdict, hazards, summary, fingerprint, job_id) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (job["project_id"], s.verdict, Jsonb([h.model_dump() for h in s.hazards]),
         s.summary, (job["input"] or {}).get("fingerprint", ""), job["id"]))
    return {"verdict": s.verdict, "hazards": len(s.hazards)}


# ---------------------------------------------------------------------------
# Stage 2: the modular set (policy section 4e; modular.py)
# ---------------------------------------------------------------------------


def _clip(text: Any, limit: int) -> str:
    return str(text or "")[:limit]


def _build_digest(cur, project_id) -> dict:
    """The parts of a project's latest build pack a synthesis needs."""
    cur.execute(
        "SELECT DISTINCT ON (section) section, content FROM build_packs "
        "WHERE project_id = %s ORDER BY section, created_at DESC, id DESC",
        (project_id,),
    )
    build = {r["section"]: r["content"] for r in cur.fetchall()}
    out = {}
    if build.get("bom"):
        out["bom"] = [{"part": _clip(i.get("part"), 120), "spec": _clip(i.get("spec"), 120),
                       "unit_cost": i.get("unit_cost"), "currency": i.get("currency")}
                      for i in build["bom"].get("items", [])[:30]]
    if build.get("design"):
        out["design"] = ([_clip(r.get("url"), 200) for r in build["design"].get("repositories", [])]
                         + [f"{_clip(f.get('name'), 80)} ({f.get('kind')})"
                            for f in build["design"].get("files", [])[:15]])
    if build.get("assembly"):
        out["assembly_steps"] = [_clip(s.get("step"), 120)
                                 for s in build["assembly"].get("steps", [])[:20]]
    return out


def _projects_digest(cur, category_id=None, limit=120, detail=False) -> list[dict]:
    """Assessed projects (all, or one category's), most promising first."""
    cur.execute(
        """
        SELECT DISTINCT ON (p.id) p.id, p.name, p.status, p.summary, p.climates,
               p.serves, p.score, c.name AS category, c.track, a.rationale,
               sc.licence, COALESCE(sc.licence_class, 'unchecked') AS licence_class
        FROM projects p JOIN assessments a ON a.project_id = p.id
        LEFT JOIN need_categories c ON c.id = p.category_id
        LEFT JOIN LATERAL (SELECT licence, licence_class FROM source_checks
                           WHERE project_id = p.id
                           ORDER BY checked_at DESC, id DESC LIMIT 1) sc ON TRUE
        WHERE p.status <> 'merged' AND (%s::bigint IS NULL OR p.category_id = %s::bigint
               OR EXISTS (SELECT 1 FROM project_categories pc
                          WHERE pc.project_id = p.id AND pc.category_id = %s::bigint))
        ORDER BY p.id, a.created_at DESC
        """,
        (category_id, category_id, category_id),
    )
    rows = sorted(cur.fetchall(), key=lambda r: -(r["score"] or 0))[:limit]
    out = []
    for r in rows:
        item = {"name": r["name"], "category": r["category"], "status": r["status"],
                "summary": _clip(r["summary"], 600 if detail else 300),
                "climates": r["climates"], "licence": r["licence"],
                "licence_class": r["licence_class"]}
        if r["track"] == research.DOMAIN:
            item["serves"] = r["serves"]
        if detail:
            cur.execute("SELECT finding FROM findings WHERE project_id = %s "
                        "ORDER BY confidence DESC NULLS LAST, id LIMIT 8", (r["id"],))
            item["rationale"] = _clip(r["rationale"], 500)
            item["findings"] = [_clip(f["finding"], 300) for f in cur.fetchall()]
        item.update(_build_digest(cur, r["id"]))
        if not detail:
            item.pop("assembly_steps", None)
            item["bom"] = [b["part"] for b in item.get("bom", [])][:12]
        out.append(item)
    return out


def _verified_for(row) -> dict | None:
    """The verification of a standard's current spec, if it has one."""
    if row["verification"] and row["verified_hash"] == modular.spec_hash(row["spec"]):
        return row["verification"]
    return None


def _held(row) -> bool:
    """A proposed standard waiting for the maintainer, which a synthesis
    must not rewrite: the maintainer wrote or revised it, or its current
    spec is verified for approval."""
    verification = _verified_for(row)
    return row["revised_at"] is not None or bool(
        verification and verification.get("recommendation") == "approve")


def _standards_digest(cur, approved_only=True) -> list[dict]:
    """Approved standards for modules; for standards-synthesis, every one
    not rejected, a proposed one with its verification's findings when
    they recommend revising it, so the synthesis can revise it."""
    cur.execute(
        "SELECT code, name, kind, spec, status, verification, verified_hash, revised_at "
        "FROM standards "
        + ("WHERE status = 'approved' " if approved_only else "WHERE status <> 'rejected' ")
        + "ORDER BY code"
    )
    digest = []
    for r in cur.fetchall():
        # Modules are specified from an approved standard's text: all of it.
        entry = {"code": r["code"], "name": r["name"], "kind": r["kind"],
                 "spec": r["spec"] if approved_only else _clip(r["spec"], 600)}
        if not approved_only:
            entry["status"] = r["status"]
            verification = _verified_for(r)
            if r["status"] == "proposed" and _held(r):
                entry["held"] = True
            elif (r["status"] == "proposed" and verification
                  and verification.get("recommendation") == "revise"):
                entry["spec"] = r["spec"]
                entry["verification"] = {
                    "recommendation": "revise",
                    "required_controls": [_clip(c, 400) for c in
                                          verification.get("required_controls", [])],
                    "deviations": [{"risk": d.get("risk"),
                                    "deviation": _clip(d.get("deviation"), 400)}
                                   for d in verification.get("deviations", [])],
                }
        digest.append(entry)
    return digest


def _modules_digest(cur, limit=150) -> list[dict]:
    cur.execute("SELECT code, name, kind, domain, maturity, cost_eu, cost_low_income, spec "
                "FROM modules ORDER BY domain, code LIMIT %s", (limit,))
    return [{"code": r["code"], "name": r["name"], "kind": r["kind"], "domain": r["domain"],
             "maturity": r["maturity"], "purpose": _clip(r["spec"].get("purpose"), 240),
             "interfaces": [{"standard": i.get("standard"), "role": i.get("role")}
                            for i in r["spec"].get("interfaces", [])],
             "cost_eu": r["cost_eu"], "cost_low_income": r["cost_low_income"],
             **({"non_commercial": True, "licence": r["spec"].get("licence")}
                if r["spec"].get("non_commercial") else {})}
            for r in cur.fetchall()]


def _wave_pending(cur, job_type: str, month: str) -> bool:
    """A job of this type for this month is still queued or running."""
    cur.execute("SELECT 1 FROM jobs WHERE job_type = %s AND unit_key LIKE %s "
                "AND status IN ('queued', 'running') LIMIT 1",
                (job_type, f"%:{month}"))
    return cur.fetchone() is not None


def _modular_set(cur, budget: int, month: str | None = None) -> list:
    """Stage 2, one bounded step (policy section 4e): a verification of each
    proposed standard (again whenever its spec changes); standards, then
    modules per domain once any standard is approved, then systems per
    scenario after the month's modules, then the roadmap after the month's
    systems. Each of those kinds runs once a month."""
    month = month or modular.month()
    created = []

    def enqueue(key, job_type, payload, priority=modular.PRIORITY):
        if len(created) >= budget or _unit_exists(cur, key):
            return
        job = _enqueue(cur, unit_key=key, job_type=job_type,
                       priority=priority, payload=payload)
        if job:
            created.append(job)

    # A proposed standard is verified when its spec changes; there is no
    # scheduled re-verification (maintainer decision 2026-12-12).
    cur.execute("SELECT id, code, name, kind, spec, rationale, verified_hash, status "
                "FROM standards WHERE status = 'proposed' ORDER BY id")
    for standard in cur.fetchall():
        digest = modular.spec_hash(standard["spec"])
        payload = {"standard_id": standard["id"], "spec_hash": digest,
                   **modular.verification_input(standard)}
        if standard["verified_hash"] != digest:
            enqueue(f"{modular.VERIFY}:{standard['id']}:{digest}", modular.VERIFY,
                    payload, priority=modular.VERIFY_PRIORITY)

    cur.execute("SELECT count(DISTINCT project_id) AS n FROM assessments")
    if cur.fetchone()["n"] < modular.MIN_ASSESSED_FOR_STANDARDS:
        return created
    enqueue(f"{modular.STANDARDS}:{month}", modular.STANDARDS,
            modular.standards_input(_projects_digest(cur), _standards_digest(cur, False)))

    standards = _standards_digest(cur)
    if not standards:
        return created  # modules wait for the maintainer's first approvals

    # Monthly fit review of the standards approved at least a week ago.
    adoption = _adoption(cur)
    cur.execute("SELECT code, name, kind, spec, decided_at FROM standards "
                "WHERE status = 'approved' AND decided_at < NOW() - INTERVAL '7 days' "
                "ORDER BY code")
    settled = [{"code": r["code"], "name": r["name"], "kind": r["kind"],
                "spec": r["spec"], "approved": str(r["decided_at"])[:10],
                "adoption": adoption.get(r["code"], {"modules": 0, "systems": 0})}
               for r in cur.fetchall()]
    if settled:
        enqueue(f"{modular.REVIEW}:{month}", modular.REVIEW,
                {"adoption": {s["code"]: s["adoption"] for s in settled},
                 **modular.standards_review_input(settled, _projects_digest(cur),
                                                  _modules_digest(cur))},
                priority=modular.REVIEW_PRIORITY)

    context = _standards_context(cur)
    superseded, pending, rejected = (context["superseded"], context["pending"],
                                     context["rejected"])
    for category in _focus_categories(cur):
        cur.execute("SELECT count(DISTINCT a.project_id) AS n FROM assessments a "
                    "JOIN projects p ON p.id = a.project_id WHERE p.status <> 'merged' AND "
                    + IN_CATEGORY.format(p="p", c="%(c)s"),
                    {"c": category["id"]})
        if cur.fetchone()["n"] < modular.MIN_ASSESSED_PER_DOMAIN:
            continue
        key = f"{modular.MODULES}:category:{category['id']}:{month}"
        if _unit_exists(cur, key):
            continue
        enqueue(key, modular.MODULES, {
            "category_id": category["id"],
            **modular.module_input(category, _latest_brief(cur, category["id"]),
                                   _projects_digest(cur, category["id"], 25, detail=True),
                                   standards, _modules_digest(cur), superseded,
                                   pending, rejected,
                                   library.module_proposals(cur, category["name"]))})

    if _wave_pending(cur, modular.MODULES, month):
        return created
    cur.execute("SELECT count(*) AS n FROM modules")
    if cur.fetchone()["n"] < modular.MIN_MODULES_FOR_SYSTEMS:
        return created
    briefs = _briefs_digest(cur)
    for scenario in modular.SCENARIOS:
        key = f"{modular.SYSTEMS}:{scenario}:{month}"
        if not _unit_exists(cur, key):
            enqueue(key, modular.SYSTEMS, {
                "scenario": scenario,
                **modular.system_input(scenario, briefs, _modules_digest(cur), standards)})

    if _wave_pending(cur, modular.SYSTEMS, month):
        return created
    cur.execute("SELECT code, name, scenario, cost_eu, cost_low_income, modules, spec "
                "FROM systems ORDER BY scenario, code")
    systems = [{"code": r["code"], "name": r["name"], "scenario": r["scenario"],
                "purpose": _clip(r["spec"].get("purpose"), 300),
                "modules": [m.get("module") for m in r["modules"]],
                "missing_modules": r["spec"].get("missing_modules", []),
                "cost_eu": r["cost_eu"], "cost_low_income": r["cost_low_income"]}
               for r in cur.fetchall()]
    if not systems:
        return created
    key = f"{modular.ROADMAP}:{month}"
    if not _unit_exists(cur, key):
        cur.execute("SELECT version, summary, steps FROM roadmaps WHERE status = 'approved' "
                    "ORDER BY created_at DESC LIMIT 1")
        previous = cur.fetchone()
        cur.execute("SELECT code, profile FROM sites ORDER BY code")
        sites = [{"code": r["code"], **r["profile"]} for r in cur.fetchall()]
        enqueue(key, modular.ROADMAP, {
            "version": month,
            **modular.roadmap_input(month, systems, _modules_digest(cur), standards,
                                    previous, sites)})
    return created


def _standards_context(cur) -> dict[str, Any]:
    """The standards a stage 2 job works against: approved ones in full,
    superseded codes with their successors, and those waiting for the
    maintainer or turned down (so modules reference rather than duplicate
    them)."""
    cur.execute("SELECT supersedes, code FROM standards "
                "WHERE status = 'approved' AND supersedes IS NOT NULL")
    superseded = {r["supersedes"]: r["code"] for r in cur.fetchall()}
    cur.execute("SELECT code, name, kind, spec, status, decision_note FROM standards "
                "WHERE status IN ('proposed', 'rejected') ORDER BY code")
    pending, rejected = [], []
    for r in cur.fetchall():
        if r["status"] == "proposed":
            pending.append({"code": r["code"], "name": r["name"], "kind": r["kind"],
                            "spec": _clip(r["spec"], 300)})
        else:
            rejected.append({"code": r["code"], "name": r["name"],
                             "why": _clip(r["decision_note"], 200)})
    return {"approved": _standards_digest(cur), "superseded": superseded,
            "pending": pending, "rejected": rejected}


#: Stage 2 jobs whose standards and modules are read again when claimed.
#: A wave can wait days in the queue, and the maintainer decides standards
#: meanwhile: the October 2026 module wave was queued with 3 approved
#: standards, 16 more were approved before it ran, and it proposed
#: duplicates of them.
REFRESH_ON_CLAIM = (modular.MODULES, modular.SYSTEMS, modular.ROADMAP)

KNOWN_OWN, KNOWN_INHERITED = 80, 40


def _research_subject(cur, project_id, question_id=None) -> tuple[int | None, int | None]:
    """(capability id, implementation id) research is about: the question's
    subject, else the project's graph record, else its linked capability."""
    if question_id:
        cur.execute("SELECT subject_capability_id AS c, subject_implementation_id AS i "
                    "FROM questions WHERE id = %s", (question_id,))
        q = cur.fetchone()
        if q and (q["c"] or q["i"]):
            return q["c"], q["i"]
    if project_id:
        cur.execute("SELECT project_subject(%s) AS i, capability_id AS c FROM projects "
                    "WHERE id = %s", (project_id, project_id))
        p = cur.fetchone()
        if p and p["i"]:
            return None, p["i"]
        if p and p["c"]:
            return p["c"], None
    return None, None


def _knowledge(cur, project_id, questions: bool = False, question_id=None) -> dict:
    """What Applied Commons already knows that bears on a piece of research,
    keyed to its technical subject (closeout 2026-12-17; knowledge.py): the
    subject's own findings (ids, so a worker can revise one) and assessments,
    and the knowledge it inherits from the technologies it realises,
    specialises, contains or depends on, each with its path, applicability
    and sources. A project is only the container: its questions answered (and,
    for a review to triage, its open ones). Research with no subject knows
    only its project's own findings. Superseded findings are left out;
    disputed ones say so."""
    cap, impl = _research_subject(cur, project_id, question_id)
    k = knowledge.of_subject(cur, capability_id=cap, implementation_id=impl)
    if k is not None:
        known = knowledge.for_job(k, KNOWN_OWN, KNOWN_INHERITED)
    else:
        cur.execute(
            "SELECT id, finding, confidence, status FROM findings WHERE project_id = %s "
            "AND status <> 'superseded' ORDER BY confidence DESC NULLS LAST, id LIMIT %s",
            (project_id, KNOWN_OWN))
        known = {"subject": None,
                 "findings": [{"id": f["id"], "finding": f["finding"][:600],
                               "confidence": f["confidence"],
                               **({"status": f["status"]} if f["status"] == "disputed" else {})}
                              for f in cur.fetchall()]}
    if project_id:
        cur.execute("SELECT id, question, status FROM questions WHERE project_id = %s "
                    "ORDER BY id", (project_id,))
    else:
        cur.execute("SELECT id, question, status FROM questions WHERE "
                    "subject_capability_id IS NOT DISTINCT FROM %s AND "
                    "subject_implementation_id IS NOT DISTINCT FROM %s ORDER BY id", (cap, impl))
    qs = cur.fetchall()
    known["answered_questions"] = [q["question"][:300] for q in qs
                                   if q["status"] == "answered"][:40]
    if questions:
        known["questions"] = [{"id": q["id"], "question": q["question"][:300],
                               "status": q["status"]}
                              for q in qs if q["status"] in ("open", "candidate")][:100]
    return known


def _known_ids(payload: dict) -> set[int]:
    return knowledge.finding_ids((payload or {}).get("known") or {})


def _apply_revisions(cur, job: dict, revisions) -> int:
    """Mark known findings superseded or disputed, as a worker's sourced
    revision says; only findings the job was shown, and the reason stays in
    the job's output (its provenance)."""
    allowed = _known_ids(job["input"])
    done = 0
    for rev in revisions if isinstance(revisions, list) else []:
        if not isinstance(rev, dict):
            continue
        try:
            fid = int(rev.get("finding_id"))
        except (TypeError, ValueError):
            continue
        status = str(rev.get("status") or "").strip().lower()
        if fid in allowed and status in research.FINDING_REVISIONS:
            cur.execute("UPDATE findings SET status = %s WHERE id = %s "
                        "AND status <> 'superseded'", (status, fid))
            done += cur.rowcount
    return done


def _norm_url(url) -> str:
    return str(url or "").strip().split("#")[0].rstrip("/")


def _apply_verifications(cur, job: dict, entries, read: set, worker: str) -> dict:
    """Record, finding by finding, what a verification job found (maintainer
    2026-12-27): only for findings it was shown. Supported and partly-supported
    need an address the job lists as read, a location and the quoted passage,
    or the entry is refused. A contradicted finding is also disputed. What rests
    on a finding found not supported or contradicted is checked again
    (_recheck_dependents)."""
    shown = _known_ids(job["input"]) | {
        int(v["id"]) for v in (job["input"] or {}).get("verify") or []
        if isinstance(v, dict) and str(v.get("id", "")).isdigit()}
    counts: dict[str, Any] = {}
    failed: dict[int, dict] = {}
    for e in entries if isinstance(entries, list) else []:
        if not isinstance(e, dict):
            continue
        try:
            fid = int(e.get("finding_id"))
        except (TypeError, ValueError):
            continue
        status = str(e.get("status") or "").strip().lower()
        url = str(e.get("source_url") or "").strip()
        locator = str(e.get("locator") or "").strip()
        excerpt = str(e.get("excerpt") or "").strip()
        if fid not in shown or status not in research.VERIFY_STATES or (
                status in ("supported", "partly-supported")
                and not (url.startswith("http") and _norm_url(url) in read and locator and excerpt)):
            counts["refused"] = counts.get("refused", 0) + 1
            continue
        numbers = _numbers(_finding_text(cur, fid)) if status == "supported" else set()
        if status == "supported" and numbers and not numbers & _numbers(excerpt):
            # independent audit 2026-12-28: a passage that holds none of the finding's
            # numbers does not show the source states it
            status = "partly-supported"
            e = {**e, "limitations": ("Recorded as partly supported: the quoted passage holds none of "
                                      "the finding's figures. " + str(e.get("limitations") or ""))}
        record = {
            "status": status, "source_url": url or None, "locator": locator[:300] or None,
            "excerpt": excerpt[:600] or None,
            "limitations": str(e.get("limitations") or "").strip()[:1000] or None,
            "contradicting": [{k: str(c.get(k) or "")[:500] for k in ("source_url", "locator", "note")}
                              for c in (e.get("contradicting") or [])[:5] if isinstance(c, dict)],
            "reviewer": f"{worker} (job {job['id']})", "job_id": job["id"],
            "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        cur.execute("UPDATE findings SET verification = %s::jsonb || CASE WHEN verification IS NULL "
                    "THEN '{}'::jsonb ELSE jsonb_build_object('history', (CASE WHEN jsonb_typeof("
                    "verification->'history') = 'array' THEN verification->'history' ELSE '[]'::jsonb "
                    "END) || jsonb_build_array(verification - 'history')) END, status = CASE WHEN %s AND "
                    "status <> 'superseded' THEN 'disputed' ELSE status END WHERE id = %s",
                    (Jsonb(record), status == "contradicted", fid))
        if cur.rowcount:
            counts[status] = counts.get(status, 0) + 1
            if status in FAILED_VERIFICATION:
                failed[fid] = record
    if failed:
        counts["rechecks"] = _recheck_dependents(cur, job, failed)
    return counts


_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
_THOUSANDS = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")


def _numbers(text) -> set[str]:
    """The figures a text states: "2,000" and "2000" alike, "1,5" and "1.5" alike."""
    out = set()
    for m in _NUMBER.findall(str(text or "")):
        m = m.rstrip(",")
        out.add(m.replace(",", "") if _THOUSANDS.fullmatch(m) else m.replace(",", "."))
    return out


def _finding_text(cur, fid: int) -> str:
    cur.execute("SELECT finding FROM findings WHERE id = %s", (fid,))
    row = cur.fetchone()
    return (row or {}).get("finding") or ""


#: Verification outcomes that send what rests on a finding back for review
#: (maintainer 2026-12-27).
FAILED_VERIFICATION = ("not-supported", "contradicted")
#: At most this many rechecked findings join one pack review's focus; the
#: rest join the next review of the same revision.
PACK_RECHECKS = 6
_CITED_RANGE = re.compile(r"findings? (\d{1,7})\s*[–-]\s*(\d{1,7})")
_CITED_ONE = re.compile(r"findings? (\d{1,7})\b(?!\s*[–-])")


def _cited_findings(text) -> set[int]:
    """Finding numbers a record's text cites ("findings 4325-4334", "finding 3553")."""
    t = str(text or "")
    out = {int(a) for a in _CITED_ONE.findall(t)}
    for a, b in _CITED_RANGE.findall(t):
        if 0 <= int(b) - int(a) <= 200:
            out |= set(range(int(a), int(b) + 1))
    return out


def _failed_note(fid: int, finding: dict | None, v: dict) -> str:
    text = ((finding or {}).get("finding") or "").strip()
    note = f'Finding {fid} ("{text}") was found {v["status"]} by verification job {v["job_id"]}'
    why = (v.get("limitations") or "").strip().rstrip(".")[:300]
    against = "; ".join(" ".join(x for x in (c.get("source_url"), c.get("locator")) if x)
                        for c in v.get("contradicting") or [])[:300]
    return note + (f": {why}." if why else ".") + (f" Contradicting: {against}." if against else "")


def _recheck_dependents(cur, job: dict, failed: dict) -> dict:
    """What rests on findings a verification found not supported or
    contradicted is checked again (maintainer 2026-12-27), once for each
    verification job: each record they are about or that cites them by
    number gets a focused graph-review of its current revision, and each pack
    whose drafts were given them has them put to its next review
    (_pack_rechecks). Nothing is changed here: the reviews decide, under the
    rules that already apply to them."""
    ids = sorted(failed)
    cur.execute("SELECT id, left(finding, 200) AS finding, subject_capability_id, "
                "subject_implementation_id FROM findings WHERE id = ANY(%s)", (ids,))
    found = {f["id"]: f for f in cur.fetchall()}
    records: dict[tuple, set] = {}
    for f in found.values():
        if f["subject_capability_id"]:
            records.setdefault(("capability", f["subject_capability_id"]), set()).add(f["id"])
        if f["subject_implementation_id"]:
            records.setdefault(("implementation", f["subject_implementation_id"]), set()).add(f["id"])
    for kind, table in (("capability", "capabilities"), ("implementation", "implementations")):
        cur.execute(f"SELECT id, description FROM {table} WHERE status <> 'rejected' "
                    "AND description ~ 'findings? [0-9]'")
        for r in cur.fetchall():
            cited = _cited_findings(r["description"]) & set(ids)
            if cited:
                records.setdefault((kind, r["id"]), set()).update(cited)
    reviews: list[int] = []
    by_finding: dict[int, list] = {}
    for (kind, rid), fids in sorted(records.items()):
        table = "capabilities" if kind == "capability" else "implementations"
        cur.execute(f"SELECT * FROM {table} WHERE id = %s AND status <> 'rejected'", (rid,))
        row = cur.fetchone()
        if row is None:
            continue
        note = " ".join(_failed_note(fid, found.get(fid), failed[fid]) for fid in sorted(fids)) + (
            " Check every statement of this record that rests on these findings: say which stand on "
            "other evidence you can cite, and for any that do not, recommend revise and give the "
            "corrected statement with its source.")
        payload = {**graph.review_input(cur, kind, row),
                   "maintainer_focus": {"focus": "finding recheck", "note": note, "pick": False,
                                        "findings": sorted(fids)}}
        made = _enqueue(cur, unit_key=f"{graph.REVIEW}:{kind}:{rid}:{row['revision']}:recheck-{job['id']}",
                        job_type=graph.REVIEW, priority=graph.REVIEW_PRIORITY, payload=payload)
        if made:
            reviews.append(made["id"])
            for fid in fids:
                by_finding.setdefault(fid, []).append(made["id"])
    cur.execute(
        "SELECT f.id, array_agg(DISTINCT split_part(j.unit_key, ':', 3)) AS packs FROM findings f "
        "JOIN jobs j ON j.job_type = %s AND j.unit_key LIKE 'build-pack:draft:%%' AND jsonb_path_exists("
        "j.input->'brief', '$.*.findings[*].id ? (@ == $id || @ == $sid)', "
        "jsonb_build_object('id', f.id, 'sid', f.id::text)) WHERE f.id = ANY(%s) GROUP BY f.id",
        (research.BUILD_PACK, ids))
    packs_by = {r["id"]: sorted(r["packs"]) for r in cur.fetchall()}
    for fid in ids:
        cur.execute("UPDATE findings SET verification = verification || %s WHERE id = %s",
                    (Jsonb({"rechecks": by_finding.get(fid, []), "packs": packs_by.get(fid, [])}), fid))
    return {"reviews": reviews, "packs": sorted(set().union(*packs_by.values()))}


def _pack_rechecks(cur, item) -> tuple[list[str], list[int]]:
    """Findings this pack's drafts were given that a verification found not
    supported or contradicted, and that no review of this revision has been
    asked about yet: focus points for its review (maintainer 2026-12-27)."""
    room = max(0, min(PACK_RECHECKS, 20 - len(item.focus)))
    if not room:
        return [], []
    cur.execute(
        "SELECT id, left(finding, 160) AS finding, verification FROM findings "
        "WHERE verification->'packs' ? %s AND verification->>'status' = ANY(%s) "
        "AND id NOT IN (SELECT x::bigint FROM jobs, jsonb_array_elements_text(CASE WHEN "
        "jsonb_typeof(input->'recheck_findings') = 'array' THEN input->'recheck_findings' "
        "ELSE '[]'::jsonb END) x WHERE job_type = %s AND input->>'pack_id' = %s "
        "AND input->>'revision' = %s AND jobs.status NOT IN ('failed', 'cancelled')) ORDER BY id",
        (item.pack_id, list(FAILED_VERIFICATION), packs.REVIEW, item.pack_id, item.revision))
    rows = cur.fetchall()
    told = rows if len(rows) <= room else rows[:room - 1]
    lines = [(f'finding {r["id"]} ("{r["finding"]}"), which drafts of this pack were given, was found '
              f'{r["verification"]["status"]} by verification job {r["verification"].get("job_id")}: '
              "check every statement in these files that rests on it; one that stands only on it is "
              "a major finding")[:400] for r in told]
    rest = rows[len(told):]
    if rest:  # independent audit 2026-12-28: past the room, one point names them all
        ids = [str(r["id"]) for r in rest]
        while len(ids) > 1 and len(", ".join(ids)) > 260:
            ids.pop()
        lines.append((f"{len(rest)} more findings these drafts were given were found not supported or "
                      f"contradicted (findings {', '.join(ids)}{', …' if len(ids) < len(rest) else ''}): "
                      "check every statement that rests on them in the same way")[:400])
        rest = [r for r in rest if str(r["id"]) in ids]
    return lines, [r["id"] for r in told + rest]


def _apply_question_status(cur, job: dict, triage) -> int:
    """A review's triage of its project's questions (those it was shown)."""
    shown = {q["id"] for q in ((job["input"] or {}).get("known") or {}).get("questions") or []
             if isinstance(q, dict) and "id" in q}
    done = 0
    for item in triage if isinstance(triage, list) else []:
        if not isinstance(item, dict):
            continue
        try:
            qid = int(item.get("id"))
        except (TypeError, ValueError):
            continue
        status = str(item.get("status") or "").strip().lower()
        if qid in shown and status in research.QUESTION_TRIAGE:
            cur.execute("UPDATE questions SET status = %s WHERE id = %s AND project_id = %s",
                        (status, qid, job["project_id"]))
            done += cur.rowcount
    return done


def _with_libraries(cur, job: dict) -> dict:
    """A research job queued before research.LIBRARIES existed gets it at
    claim (any job whose instructions carry the common research text)."""
    payload = job.get("input") or {}
    text = payload.get("instructions")
    if (not isinstance(text, str) or "Use web search and page extraction." not in text
            or research.LIBRARIES in text):
        return job
    payload = dict(payload, instructions=text.rstrip() + " " + research.LIBRARIES)
    cur.execute("UPDATE jobs SET input = %s WHERE id = %s RETURNING *",
                (Jsonb(payload), job["id"]))
    return cur.fetchone()


#: Jobs whose workers research or propose records; they get the entity
#: definitions at claim (semantic consolidation 2026-12-14, section 6).
ENTITY_JOBS = frozenset({research.DISCOVERY, research.ASSESSMENT, research.LITERATURE,
                         research.REVIEW, research.RELATIONS, research.PROGRESS,
                         library.RESEARCH, graph.REVIEW})


def _with_entities(cur, job: dict) -> dict:
    """A research job's instructions with the entity definitions (added once,
    so jobs queued before them get them too)."""
    payload = job.get("input") or {}
    text = payload.get("instructions")
    if (job["job_type"] not in ENTITY_JOBS or not isinstance(text, str)
            or research.ENTITIES in text):
        return job
    payload = dict(payload, instructions=text.rstrip() + " " + research.ENTITIES)
    cur.execute("UPDATE jobs SET input = %s WHERE id = %s RETURNING *",
                (Jsonb(payload), job["id"]))
    return cur.fetchone()


def _review_subject_knowledge(cur, job: dict) -> dict | None:
    """The knowledge related to what an independent review checks: a graph
    record (a capability's is that of the technologies providing it), or the
    design an engineering pack revision is registered to."""
    payload = job.get("input") or {}
    if job["job_type"] == graph.REVIEW and payload.get("subject_type") == "implementation":
        return knowledge.of_subject(cur, implementation_id=payload.get("subject_id"))
    if job["job_type"] == graph.REVIEW and payload.get("subject_type") == "capability":
        return knowledge.of_subject(cur, capability_id=payload.get("subject_id"))
    if job["job_type"] == packs.REVIEW and payload.get("pack_id"):
        cur.execute("SELECT design_id FROM design_revisions WHERE pack_id = %s LIMIT 1",
                    (payload["pack_id"],))
        row = cur.fetchone()
        return knowledge.of_subject(cur, implementation_id=row["design_id"]) if row else None
    return None


def _refresh_on_claim(cur, job: dict) -> dict:
    """The job with its standards (and, for modules, the existing modules
    and the waiting, rejected and superseded standards) as they are now."""
    job = _with_entities(cur, _with_libraries(cur, job))
    if job["job_type"] in research.KNOWING and (job.get("project_id") or job.get("question_id")):
        # Research is keyed to its technical subject; the need layer queued
        # with older jobs is dropped (presentation refinement 2026-12-18, s. 5).
        payload = research.with_knowledge(
            job["job_type"], {k: v for k, v in (job["input"] or {}).items() if k != "maslow_level"},
            _knowledge(cur, job["project_id"], questions=job["job_type"] == research.REVIEW,
                       question_id=job.get("question_id")))
        cur.execute("UPDATE jobs SET input = %s WHERE id = %s RETURNING *",
                    (Jsonb(payload), job["id"]))
        return cur.fetchone()
    if job["job_type"] == graph.REVIEW and (job.get("input") or {}).get("subject_type") == "capability":
        # The links and requirements of a queued capability change without a
        # new revision of it: the reviewer gets them as they are now.
        cur.execute("SELECT * FROM capabilities WHERE id = %s AND revision = %s",
                    (job["input"].get("subject_id"), job["input"].get("revision")))
        row = cur.fetchone()
        if row is not None:
            record = json.loads(json.dumps(graph._review_record(cur, "capability", row), default=str))
            cur.execute("UPDATE jobs SET input = jsonb_set(input, '{record}', %s) "
                        "WHERE id = %s RETURNING *", (Jsonb(record), job["id"]))
            job = cur.fetchone()
    if job["job_type"] in (graph.REVIEW, packs.REVIEW):
        k = _review_subject_knowledge(cur, job)
        if k is None:
            return job
        cur.execute("UPDATE jobs SET input = %s WHERE id = %s RETURNING *",
                    (Jsonb(knowledge.with_context(job["input"] or {}, k)), job["id"]))
        return cur.fetchone()
    if job["job_type"] not in REFRESH_ON_CLAIM:
        return job
    context = _standards_context(cur)
    payload = dict(job["input"] or {})
    payload["approved_standards"] = context["approved"]
    if job["job_type"] == modular.MODULES:
        payload["existing_modules"] = _modules_digest(cur)
        for key, value in (("pending_standards", context["pending"]),
                           ("rejected_standards", context["rejected"]),
                           ("superseded_standards", context["superseded"])):
            if value:
                payload[key] = value
            else:
                payload.pop(key, None)
        if not context["superseded"]:
            payload.pop("superseded_note", None)
    else:
        payload["modules"] = _modules_digest(cur)
    payload["refreshed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    cur.execute("UPDATE jobs SET input = %s WHERE id = %s RETURNING *",
                (Jsonb(payload), job["id"]))
    return cur.fetchone()


def _briefs_digest(cur) -> list[dict]:
    cur.execute(
        """
        SELECT DISTINCT ON (c.id) c.name, c.layer, c.track, b.brief
        FROM need_categories c JOIN need_briefs b ON b.category_id = c.id
        ORDER BY c.id, b.created_at DESC, b.id DESC
        """
    )
    return [{"category": r["name"], "layer": r["layer"], "track": r["track"],
             "requirements": (r["brief"].get("requirements") or [])[:6],
             "constraints": (r["brief"].get("constraints") or [])[:4]}
            for r in cur.fetchall()]


def _adoption(cur) -> dict[str, dict]:
    """Per standard code: the modules that use it and the systems built
    from those modules, counted from the records."""
    cur.execute("SELECT code, standards FROM modules")
    uses = {r["code"]: set(r["standards"]) for r in cur.fetchall()}
    out: dict[str, dict] = {}
    for module, codes in uses.items():
        for code in codes:
            out.setdefault(code, {"modules": [], "systems": set()})["modules"].append(module)
    cur.execute("SELECT code, modules FROM systems")
    for system in cur.fetchall():
        for m in system["modules"]:
            for code in uses.get(m.get("module"), ()):
                out[code]["systems"].add(system["code"])
    return {code: {"modules": len(a["modules"]), "module_codes": sorted(a["modules"])[:20],
                   "systems": len(a["systems"])} for code, a in out.items()}


def _upsert_standard(cur, job_id, s, supersedes: str | None = None) -> str:
    """Insert a proposed standard, or refresh one still proposed; a
    decided standard (approved, rejected or superseded) is never
    overwritten, nor is a held one (see ``_held``: the SQL below is the
    same test). ``supersedes`` names the approved standard a revision
    would replace."""
    cur.execute(
        """
        INSERT INTO standards (code, name, kind, spec, rationale, used_by, job_id, supersedes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (code) DO UPDATE SET
            name = EXCLUDED.name, kind = EXCLUDED.kind, spec = EXCLUDED.spec,
            rationale = EXCLUDED.rationale, used_by = EXCLUDED.used_by,
            job_id = EXCLUDED.job_id,
            supersedes = COALESCE(EXCLUDED.supersedes, standards.supersedes),
            updated_at = NOW()
        WHERE standards.status = 'proposed' AND standards.revised_at IS NULL
          AND NOT COALESCE(standards.verification->>'recommendation' = 'approve'
                           AND standards.verified_hash = left(encode(sha256(
                               convert_to(standards.spec, 'UTF8')), 'hex'), 16), false)
        RETURNING status
        """,
        (s.code, s.name, s.kind, s.spec, s.rationale, Jsonb(s.used_by), job_id, supersedes),
    )
    row = cur.fetchone()
    return row["status"] if row else "kept"


def _store_modular(cur, job, result) -> dict:
    job_type, job_id, inp = job["job_type"], job["id"], job["input"] or {}
    if job_type == modular.VERIFY:
        # Recorded against the spec that was verified; a spec changed since
        # stays unverified and gets a new verification. An approved
        # standard's yearly re-verification is recorded the same way.
        cur.execute(
            "UPDATE standards SET verification = %s, verified_hash = %s, verified_at = NOW() "
            "WHERE id = %s AND status IN ('proposed', 'approved') RETURNING id",
            (Jsonb(result.verification.model_dump()), inp.get("spec_hash"),
             inp.get("standard_id")),
        )
        return {"verified": cur.fetchone() is not None,
                "outcome": result.verification.outcome}

    if job_type == modular.STANDARDS:
        statuses = [_upsert_standard(cur, job_id, s) for s in result.standards]
        return {"standards": len(statuses)}

    if job_type == modular.REVIEW:
        # Each approved standard's fit; a revision becomes a proposal that
        # supersedes it once approved (after its own verification).
        adoption = inp.get("adoption") or {}
        month = (job.get("unit_key") or "").rsplit(":", 1)[-1] or modular.month()
        stored = revisions = 0
        for review in result.reviews:
            cur.execute("SELECT id FROM standards WHERE code = %s AND status = 'approved'",
                        (review.code,))
            row = cur.fetchone()
            if row is None:
                continue
            revision = None
            if review.revision is not None:
                rev = review.revision
                if rev.code == review.code:
                    rev = rev.model_copy(update={"code": modular.slug(f"{rev.code}-rev-{month}")})
                if _upsert_standard(cur, job_id, rev, supersedes=review.code) != "kept":
                    revision, revisions = rev.code, revisions + 1
            cur.execute(
                "INSERT INTO standard_reviews (standard_id, month, adoption, conflicts, "
                "recommendation, rationale, revision, job_id) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (row["id"], month, Jsonb(adoption.get(review.code) or {}),
                 Jsonb([c.model_dump() for c in review.conflicts]), review.recommendation,
                 review.rationale, revision, job_id))
            stored += 1
        return {"reviews": stored, "revisions": revisions}

    if job_type == modular.MODULES:
        cur.execute("SELECT p.id, p.name, sc.licence, sc.licence_class FROM projects p "
                    "LEFT JOIN LATERAL (SELECT licence, licence_class FROM source_checks "
                    "WHERE project_id = p.id ORDER BY checked_at DESC, id DESC LIMIT 1) sc "
                    "ON TRUE WHERE p.status <> 'merged' AND "
                    + IN_CATEGORY.format(p="p", c="%(c)s"),
                    {"c": inp.get("category_id")})
        by_name = {r["name"].lower(): r for r in cur.fetchall()}
        stored, refused = 0, []
        for m in result.modules:
            sources = [by_name[n.lower()] for n in m.source_projects if n.lower() in by_name]
            # Licence terms are decided here, from the source checks, not
            # taken on the model's word (policy section 9).
            terms = modular.module_terms(m.licence, m.licence_note, sources)
            if "refused" in terms:
                refused.append({"code": m.code, "reason": terms["refused"]})
                continue
            for s in m.new_standards:
                _upsert_standard(cur, job_id, s)
            projects = sorted({s["id"] for s in sources})
            spec = {**m.model_dump(exclude={"new_standards"}), **terms}
            cur.execute("SELECT maturity, projects, spec FROM modules WHERE code = %s", (m.code,))
            old = cur.fetchone()
            maturity = m.maturity
            if old:
                if modular.MATURITY.index(old["maturity"]) > modular.MATURITY.index(maturity):
                    maturity = old["maturity"]  # built/tested come from trials
                projects = sorted(set(projects) | set(old["projects"]))
                spec["domains"] = sorted(set(old["spec"].get("domains", [])) | {inp["domain"]})
            else:
                spec["domains"] = [inp["domain"]]
            cur.execute(
                """
                INSERT INTO modules (code, name, kind, domain, maturity, cost_eu,
                                     cost_low_income, standards, projects, spec, job_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (code) DO UPDATE SET
                    name = EXCLUDED.name, kind = EXCLUDED.kind, maturity = EXCLUDED.maturity,
                    cost_eu = EXCLUDED.cost_eu, cost_low_income = EXCLUDED.cost_low_income,
                    standards = EXCLUDED.standards, projects = EXCLUDED.projects,
                    spec = EXCLUDED.spec, job_id = EXCLUDED.job_id, updated_at = NOW()
                """,
                (m.code, m.name, m.kind, inp["domain"], maturity, m.cost_eu,
                 m.cost_low_income, Jsonb(sorted({i.standard for i in m.interfaces})),
                 Jsonb(projects), Jsonb(spec), job_id),
            )
            stored += 1
        return {"modules": stored, **({"refused": refused} if refused else {})}

    if job_type == modular.SYSTEMS:
        scenario = inp["scenario"]
        cur.execute("SELECT code, spec FROM modules WHERE (spec->>'non_commercial')::boolean")
        nc_modules = {r["code"]: r["spec"].get("licence") for r in cur.fetchall()}
        for s in result.systems:
            code = s.code if s.code.startswith(scenario) else modular.slug(f"{scenario}-{s.code}")
            # Everything built from a non-commercial module is non-commercial.
            nc = sorted({m.module for m in s.modules if m.module in nc_modules})
            spec = {**s.model_dump(), "non_commercial": bool(nc),
                    **({"non_commercial_modules": nc,
                        "licences": sorted({nc_modules[c] for c in nc if nc_modules[c]})}
                       if nc else {})}
            cur.execute(
                """
                INSERT INTO systems (code, name, scenario, cost_eu, cost_low_income,
                                     modules, spec, job_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (code) DO UPDATE SET
                    name = EXCLUDED.name, cost_eu = EXCLUDED.cost_eu,
                    cost_low_income = EXCLUDED.cost_low_income, modules = EXCLUDED.modules,
                    spec = EXCLUDED.spec, job_id = EXCLUDED.job_id, updated_at = NOW()
                """,
                (code, s.name, scenario, s.cost_eu, s.cost_low_income,
                 Jsonb([m.model_dump() for m in s.modules]), Jsonb(spec), job_id),
            )
        return {"systems": len(result.systems)}

    # roadmap-revision: a new proposed version; older proposals are superseded.
    version = inp.get("version") or modular.month()
    cur.execute("SELECT count(*) AS n FROM roadmaps WHERE version LIKE %s", (f"{version}%",))
    n = cur.fetchone()["n"]
    version = version if n == 0 else f"{version}-{n + 1}"
    cur.execute("UPDATE roadmaps SET status = 'superseded' WHERE status = 'proposed'")
    road = result.roadmap
    cur.execute(
        "INSERT INTO roadmaps (version, summary, steps, job_id) VALUES (%s, %s, %s, %s)",
        (version, road.summary, Jsonb([s.model_dump() for s in road.steps]), job_id),
    )
    return {"roadmap": version}


@app.get("/portfolio")
def portfolio():
    """Projects ranked by their latest rubric score, with recent decisions."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT p.id, p.code, p.name, p.status, p.maslow_level,
                       c.name AS category, p.score, p.source_uris,
                       (SELECT count(*) FROM questions q WHERE q.project_id = p.id) AS questions,
                       (SELECT count(*) FROM findings f WHERE f.project_id = p.id) AS findings
                FROM projects p LEFT JOIN need_categories c ON c.id = p.category_id
                WHERE p.status <> 'merged'
                ORDER BY (p.status = 'active') DESC, p.score DESC NULLS LAST, p.id
                """
            )
            projects = cur.fetchall()
            cur.execute(
                "SELECT project_id, decision, rationale, author, policy_revision, created_at "
                "FROM decisions ORDER BY id DESC LIMIT 50"
            )
            decisions = cur.fetchall()
    return {"projects": projects, "decisions": decisions}


#: Catalogue stage of a project, from its status and decisions.
_STAGE_SQL = """
    CASE
        WHEN p.status = 'merged' THEN 'merged'
        WHEN p.status = 'parked' THEN 'parked'
        WHEN p.status = 'completed' THEN 'built'
        WHEN p.status = 'active' AND EXISTS (
            SELECT 1 FROM decisions d WHERE d.project_id = p.id AND d.decision = 'build')
            THEN 'build pack'
        WHEN p.status = 'active' THEN 'fit research'
        WHEN EXISTS (SELECT 1 FROM assessments a WHERE a.project_id = p.id) THEN 'screened'
        ELSE 'discovered'
    END
"""


@app.get("/catalogue")
def catalogue():
    """Every project with its catalogue stage, scores and progress, and
    ``updated_at``: the latest change to anything shown in its record (for
    one-way publishing such as the Notion sync). Read-only."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT p.id, p.code, p.name, p.status, p.form, {_STAGE_SQL} AS stage,
                       p.maslow_level AS layer, c.name AS category, p.score,
                       p.summary, p.source_uris, p.steer, p.steer_note, p.priority,
                       COALESCE(c.track, 'need') AS track, p.serves, p.climates,
                       (SELECT d.decision FROM decisions d WHERE d.project_id = p.id
                        ORDER BY d.id DESC LIMIT 1) AS decision,
                       (SELECT count(*) FROM questions q WHERE q.project_id = p.id
                          AND q.status <> 'candidate') AS questions,
                       (SELECT count(*) FROM questions q WHERE q.project_id = p.id
                          AND q.status = 'answered') AS answered,
                       (SELECT count(*) FROM findings f WHERE f.project_id = p.id) AS findings,
                       (SELECT count(DISTINCT b.section) FROM build_packs b
                        WHERE b.project_id = p.id) AS build_sections,
                       GREATEST(
                           p.created_at, p.steered_at, p.prioritised_at,
                           (SELECT max(created_at) FROM decisions WHERE project_id = p.id),
                           (SELECT max(created_at) FROM assessments WHERE project_id = p.id),
                           (SELECT max(created_at) FROM reviews WHERE project_id = p.id),
                           (SELECT max(created_at) FROM findings WHERE project_id = p.id),
                           (SELECT max(created_at) FROM build_packs WHERE project_id = p.id),
                           (SELECT max(created_at) FROM design_archives WHERE project_id = p.id),
                           (SELECT max(created_at) FROM questions WHERE project_id = p.id),
                           (SELECT max(added_at) FROM project_categories WHERE project_id = p.id)
                       ) AS updated_at,
                       (SELECT COALESCE(jsonb_agg(c2.name ORDER BY c2.layer NULLS LAST, c2.name),
                                        '[]'::jsonb)
                        FROM project_categories pc JOIN need_categories c2 ON c2.id = pc.category_id
                        WHERE pc.project_id = p.id AND c2.track <> 'retired') AS also_in,
                       (SELECT COALESCE(jsonb_agg(jsonb_build_object(
                                   'id', m.id, 'code', m.code, 'name', m.name) ORDER BY m.id),
                                        '[]'::jsonb)
                        FROM projects m WHERE m.merged_into = p.id) AS merged,
                       sc.licence, COALESCE(sc.licence_class, 'unchecked') AS licence_class,
                       sc.last_activity, sc.archived AS repository_archived,
                       sc.checked_at AS sources_checked_at,
                       (SELECT verdict FROM safety_reviews WHERE project_id = p.id
                        ORDER BY created_at DESC, id DESC LIMIT 1) AS safety,
                       (SELECT count(*) FROM jsonb_array_elements(sc.links) l
                        WHERE l->>'state' IN ('broken', 'unreachable')) AS broken_links
                FROM projects p LEFT JOIN need_categories c ON c.id = p.category_id
                LEFT JOIN LATERAL (SELECT * FROM source_checks WHERE project_id = p.id
                                   ORDER BY checked_at DESC, id DESC LIMIT 1) sc ON TRUE
                WHERE p.status <> 'merged'
                ORDER BY p.maslow_level, c.name, p.score DESC NULLS LAST, p.id
                """
            )
            return {"projects": cur.fetchall(),
                    "stages": ["discovered", "screened", "fit research",
                               "build pack", "built", "parked"]}


@app.get("/briefs")
def briefs():
    """The latest need brief of each need category that has one."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT ON (c.id) c.id AS category_id, c.layer, c.name,
                       c.scope, c.track, b.brief, b.created_at
                FROM need_categories c JOIN need_briefs b ON b.category_id = c.id
                ORDER BY c.id, b.created_at DESC, b.id DESC
                """
            )
            return cur.fetchall()


@app.get("/projects/{project_id}/record")
def project_record(project_id: int):
    """Everything known about one project, for reading: assessment,
    reviews, decisions, questions with their findings, evidence, the
    latest build pack sections and archived design files."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT p.id, p.code, p.name, p.status, p.form, {_STAGE_SQL} AS stage,
                       p.maslow_level AS layer, c.name AS category, p.category_id,
                       p.score, p.summary, p.source_uris, p.steer, p.steer_note, p.priority,
                       p.merged_into,
                       COALESCE(c.track, 'need') AS track, p.serves, p.climates,
                       p.created_at
                FROM projects p LEFT JOIN need_categories c ON c.id = p.category_id
                WHERE p.id = %s
                """,
                (project_id,),
            )
            project = cur.fetchone()
            if project is None:
                raise HTTPException(status_code=404, detail="no such project")

            def rows(query):
                cur.execute(query, (project_id,))
                return cur.fetchall()

            assessments = rows(
                "SELECT scores, composite, requirements, rationale, created_at "
                "FROM assessments WHERE project_id = %s ORDER BY id DESC LIMIT 1")
            questions = rows(
                "SELECT id, question, status, priority, created_at FROM questions "
                "WHERE project_id = %s AND status <> 'candidate' "
                "ORDER BY priority DESC NULLS LAST, id")
            # A superseded finding is not knowledge; a disputed one is shown
            # as disputed.
            findings = rows(
                "SELECT id, question_id, finding, confidence, status, job_id, verification, created_at "
                "FROM findings WHERE project_id = %s AND status <> 'superseded' "
                "ORDER BY id")
            for f in findings:  # as research and packs are shown it (independent audit 2026-12-28)
                f["verification"] = knowledge._verification(f["verification"]) if f["verification"] else None
            for q in questions:
                q["findings"] = [f for f in findings if f["question_id"] == q["id"]]
            # The technical record research on the project belongs to, and
            # what it serves, derived from the graph (migration 035). The
            # stored category is history.
            cur.execute(
                "SELECT i.code, i.kind, i.name, c.code AS capability, i.capability_id "
                "FROM implementations i JOIN capabilities c ON c.id = i.capability_id "
                "WHERE i.id = project_subject(%s)", (project_id,))
            subject = cur.fetchone()
            serves = []
            if subject is not None:
                cur.execute(
                    "SELECT DISTINCT c.name AS category, c.track, n.code AS need, s.basis "
                    "FROM capability_serves s JOIN need_categories c ON c.id = s.category_id "
                    "LEFT JOIN needs n ON n.id = s.need_id WHERE s.capability_id = %s "
                    "AND c.track <> 'retired' ORDER BY c.track, c.name, n.code",
                    (subject.pop("capability_id"),))
                serves = cur.fetchall()
            return {
                "project": project,
                "subject": subject,
                "serves": serves,
                "brief": (_latest_brief(cur, project["category_id"])
                          if project["category_id"] else None),
                "assessment": assessments[0] if assessments else None,
                "reviews": rows(
                    "SELECT review_number, recommended, outcome, scores, composite, "
                    "fit, rationale, gaps, created_at FROM reviews "
                    "WHERE project_id = %s ORDER BY id"),
                "decisions": rows(
                    "SELECT decision, rationale, author, created_at FROM decisions "
                    "WHERE project_id = %s ORDER BY id"),
                "questions": questions,
                "other_findings": [f for f in findings if f["question_id"] is None],
                "evidence": rows(
                    "SELECT DISTINCT ON (source_uri) source_uri, title, source_type "
                    "FROM evidence WHERE project_id = %s AND source_uri IS NOT NULL "
                    "ORDER BY source_uri, id"),
                "build": {r["section"]: r["content"] for r in rows(
                    "SELECT DISTINCT ON (section) section, content FROM build_packs "
                    "WHERE project_id = %s ORDER BY section, created_at DESC, id DESC")},
                "archives": rows(
                    "SELECT source_uri, kind, revision, resolved_revision, licence, "
                    "status, path, bytes, sha256, note, created_at "
                    "FROM design_archives WHERE project_id = %s ORDER BY id"),
                "preservation": rows(
                    "WITH me AS (SELECT %s::bigint AS id) "
                    "SELECT source_uri, service, status, reference, captured_at, checked_at "
                    "FROM design_preservation WHERE source_uri IN ("
                    "SELECT source_uri FROM design_archives WHERE project_id = (SELECT id FROM me) "
                    "UNION SELECT repository FROM source_checks "
                    "WHERE project_id = (SELECT id FROM me)) ORDER BY source_uri, service"),
                "check": next(iter(rows(
                    "SELECT links, licence, licence_class, licence_source, repository, "
                    "last_activity, archived, checked_at FROM source_checks "
                    "WHERE project_id = %s ORDER BY checked_at DESC, id DESC LIMIT 1")), None),
                "safety": next(iter(rows(
                    "SELECT verdict, hazards, summary, created_at FROM safety_reviews "
                    "WHERE project_id = %s ORDER BY created_at DESC, id DESC LIMIT 1")), None),
                # What the latest review consolidated from all research so far.
                "knowledge": next(iter(rows(
                    "SELECT output->'review'->'knowledge' AS knowledge, completed_at "
                    "FROM jobs WHERE project_id = %s AND job_type = 'project-review' "
                    "AND status = 'completed' "
                    "AND jsonb_typeof(output->'review'->'knowledge') = 'object' "
                    "ORDER BY completed_at DESC, id DESC LIMIT 1")), None),
            }


@app.get("/standards")
def get_standards():
    """Interface standards, proposed and decided (section 4e), with their
    verification (``verified``: the current spec was verified), what they
    supersede or are superseded by, their adoption counted from the
    records, and the latest fit review."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT s.id, s.code, s.name, s.kind, s.spec, s.rationale, s.used_by,
                       s.status, s.decision_note, s.decided_at, s.verification,
                       s.verified_hash, s.verified_at, s.created_at, s.updated_at,
                       s.supersedes, s.revised_at, s.revision_note, s.history,
                       (SELECT n.code FROM standards n WHERE n.supersedes = s.code
                        AND n.status <> 'rejected' ORDER BY n.id DESC LIMIT 1) AS superseded_by,
                       (SELECT to_jsonb(r) - 'standard_id' - 'job_id' FROM standard_reviews r
                        WHERE r.standard_id = s.id
                        ORDER BY r.created_at DESC, r.id DESC LIMIT 1) AS review
                FROM standards s ORDER BY s.kind, s.code
                """
            )
            rows = cur.fetchall()
            adoption = _adoption(cur)
    for row in rows:
        row["verified"] = row.pop("verified_hash") == modular.spec_hash(row["spec"])
        row["adoption"] = adoption.get(row["code"], {"modules": 0, "module_codes": [],
                                                     "systems": 0})
    return rows


@app.post("/standards", status_code=201)
def propose_standard(item: StandardProposal):
    """The maintainer proposes a standard (one a synthesis missed, or a
    revision of an approved one under a new code). It is verified and
    decided like any other, and no synthesis rewrites it."""
    with db() as conn:
        with conn.cursor() as cur:
            if item.supersedes:
                cur.execute("SELECT 1 FROM standards WHERE code = %s AND status = 'approved'",
                            (item.supersedes,))
                if cur.fetchone() is None:
                    raise HTTPException(status_code=409,
                                        detail="supersedes must name an approved standard")
            cur.execute(
                "INSERT INTO standards (code, name, kind, spec, rationale, used_by, "
                "supersedes, revised_at, revision_note) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), %s) "
                "ON CONFLICT (code) DO NOTHING RETURNING id, code, status",
                (item.code, item.name, item.kind, item.spec, item.rationale,
                 Jsonb(item.used_by), item.supersedes, item.note or None),
            )
            row = cur.fetchone()
        conn.commit()
    if row is None:
        raise HTTPException(status_code=409, detail="a standard with this code exists")
    return row


@app.post("/standards/{standard_id}/revision")
def revise_standard(standard_id: int, item: StandardRevision):
    """The maintainer revises a proposed standard in place, for example to
    meet its verification's required controls. The earlier version and its
    verification go to history; the new spec is verified before it can be
    approved, and no synthesis rewrites it. A decided standard changes only
    through a new proposal that supersedes it."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT status, name, spec, rationale, used_by, verification, "
                        "verified_at, revision_note FROM standards WHERE id = %s FOR UPDATE",
                        (standard_id,))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="not found")
            if row["status"] != "proposed":
                raise HTTPException(status_code=409, detail=(
                    f"standard is {row['status']}: propose a revision under a new code "
                    "(POST /standards with supersedes)"))
            earlier = {"name": row["name"], "spec": row["spec"], "rationale": row["rationale"],
                       "used_by": row["used_by"], "verification": row["verification"],
                       "verified_at": str(row["verified_at"]) if row["verified_at"] else None,
                       "note": row["revision_note"], "replaced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            used_by = None if item.used_by is None else [str(u)[:200] for u in item.used_by]
            cur.execute(
                "UPDATE standards SET spec = %s, name = COALESCE(%s, name), "
                "rationale = COALESCE(%s, rationale), used_by = COALESCE(%s, used_by), "
                "verification = NULL, verified_hash = NULL, verified_at = NULL, "
                "history = history || %s, revised_at = NOW(), revision_note = %s, "
                "updated_at = NOW() WHERE id = %s RETURNING id, code, status",
                (item.spec, item.name, item.rationale,
                 None if used_by is None else Jsonb(used_by), Jsonb([earlier]),
                 item.note or None, standard_id),
            )
            result = cur.fetchone()
        conn.commit()
    return result


@app.post("/standards/{standard_id}/verification", dependencies=MAINTAINER)
def verify_standard(standard_id: int, item: MaintainerVerification):
    """Record a verification the maintainer supplies (for example, done by
    an assistant with more capacity than the research worker), against the
    spec it checked. ``verified_by`` is kept with it, and the standard's
    queued verification jobs are removed. Refused while a verification job
    is running for the standard, or if the spec has changed since."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT status, spec FROM standards WHERE id = %s FOR UPDATE",
                        (standard_id,))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="not found")
            if row["status"] not in ("proposed", "approved"):
                raise HTTPException(status_code=409, detail=f"standard is {row['status']}")
            if item.spec_hash != modular.spec_hash(row["spec"]):
                raise HTTPException(status_code=409,
                                    detail="the spec has changed since it was verified")
            cur.execute("SELECT 1 FROM jobs WHERE job_type = %s AND status = 'running' "
                        "AND input->>'standard_id' = %s", (modular.VERIFY, str(standard_id)))
            if cur.fetchone():
                raise HTTPException(status_code=409,
                                    detail="a verification job is running for this standard")
            verification = {**item.verification.model_dump(), "verified_by": item.verified_by}
            cur.execute("UPDATE standards SET verification = %s, verified_hash = %s, "
                        "verified_at = NOW() WHERE id = %s",
                        (Jsonb(verification), item.spec_hash, standard_id))
            cur.execute("DELETE FROM jobs WHERE job_type = %s AND status = 'queued' "
                        "AND input->>'standard_id' = %s RETURNING id",
                        (modular.VERIFY, str(standard_id)))
            removed = len(cur.fetchall())
        conn.commit()
    return {"id": standard_id, "verified": True, "outcome": item.verification.outcome,
            "removed_jobs": removed}


def _decide_on(table: str, item_id: int, item: Decision) -> dict:
    with db() as conn:
        with conn.cursor() as cur:
            if table == "roadmaps" and item.decision == "approved":
                # One approved roadmap at a time: the older one is superseded.
                cur.execute("UPDATE roadmaps SET status = 'superseded' "
                            "WHERE status = 'approved' AND id <> %s", (item_id,))
            cur.execute(
                f"UPDATE {table} SET status = %s, decision_note = %s, decided_at = NOW() "
                f"WHERE id = %s RETURNING id, status",
                (item.decision, item.note or None, item_id),
            )
            result = cur.fetchone()
        conn.commit()
    if result is None:
        raise HTTPException(status_code=404, detail="not found")
    return result


@app.post("/standards/{standard_id}/decision", dependencies=MAINTAINER)
def decide_standard(standard_id: int, item: Decision):
    """The maintainer approves or rejects a proposed standard; modules are
    specified only against approved ones. Approval needs a verification of
    the current spec (standard-verification); rejection does not.
    Approving a revision supersedes the standard it replaces; rejecting an
    approved standard retires it."""
    if item.decision == "approved":
        with db() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT spec, verified_hash FROM standards WHERE id = %s",
                            (standard_id,))
                row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="not found")
        if row["verified_hash"] != modular.spec_hash(row["spec"]):
            raise HTTPException(status_code=409,
                                detail="not verified yet: approve after its verification")
    result = _decide_on("standards", standard_id, item)
    if item.decision == "approved":
        with db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE standards SET status = 'superseded', decided_at = NOW() "
                    "WHERE status = 'approved' AND code = (SELECT supersedes FROM standards "
                    "WHERE id = %s)", (standard_id,))
            conn.commit()
    return result


@app.get("/modules")
def get_modules():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, code, name, kind, domain, maturity, cost_eu, "
                        "cost_low_income, standards, projects, spec, created_at, updated_at "
                        "FROM modules ORDER BY domain, code")
            return cur.fetchall()


@app.get("/systems")
def get_systems():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, code, name, scenario, cost_eu, cost_low_income, "
                        "modules, spec, created_at, updated_at FROM systems "
                        "ORDER BY scenario, code")
            return cur.fetchall()


@app.get("/roadmaps")
def get_roadmaps():
    """Roadmap versions, newest first (proposed, approved, superseded)."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, version, status, summary, steps, decision_note, "
                        "decided_at, created_at FROM roadmaps ORDER BY created_at DESC, id DESC")
            return cur.fetchall()


@app.post("/roadmaps/{roadmap_id}/decision", dependencies=MAINTAINER)
def decide_roadmap(roadmap_id: int, item: Decision):
    return _decide_on("roadmaps", roadmap_id, item)


@app.post("/sites")
def set_site(item: SiteIn):
    """A proving-ground profile, set from a private file on the host; it
    reaches only roadmap revisions."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sites (code, profile) VALUES (%s, %s) ON CONFLICT (code) "
                "DO UPDATE SET profile = EXCLUDED.profile, updated_at = NOW() "
                "RETURNING code, updated_at",
                (item.code, Jsonb(item.profile)),
            )
            result = cur.fetchone()
        conn.commit()
    return result


#: Written into an archive note once the archiver has considered the
#: project's own licence for a source without one (see archives_pending).
PROJECT_LICENCE_WEIGHED = "project licence weighed"
#: Written into the note of a licence skip once non-commercial licences are
#: archived too (2026-10-23): an older licence skip is offered once more.
NON_COMMERCIAL_WEIGHED = "non-commercial weighed"
#: Project licence classes that may cover the project's own files as
#: archived copies (a non-commercial copy is labelled so).
ARCHIVABLE_CLASSES = ("open", "share-alike", "non-commercial")


@app.get("/archives/pending")
def archives_pending(limit: int = 20):
    """Design sources from the latest build pack 'design' sections that
    have no archive record yet (ops/archive/archive-designs.py).

    Each item carries the project's own checked licence when it is open,
    with the places the project is hosted (its repository and source
    URLs): a file the project hosts itself, given no licence of its own,
    is covered by the project's. A source skipped for want of a licence is
    offered once more when its project's licence is open, until the
    archiver has weighed that licence (its note says so). A source skipped
    for its licence before non-commercial copies were kept is offered once
    more too."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT ON (b.project_id) b.project_id, p.code, p.source_uris, b.content,
                       sc.licence AS project_licence, sc.licence_class, sc.repository
                FROM build_packs b JOIN projects p ON p.id = b.project_id
                LEFT JOIN LATERAL (SELECT licence, licence_class, repository FROM source_checks
                                   WHERE project_id = p.id ORDER BY checked_at DESC LIMIT 1) sc
                       ON true
                WHERE b.section = 'design'
                ORDER BY b.project_id, b.created_at DESC, b.id DESC
                """
            )
            packs = cur.fetchall()
            # A failed attempt is retried after a day; archived and skipped
            # sources are settled.
            cur.execute(
                "SELECT project_id, source_uri, revision, status, licence, note "
                "FROM design_archives "
                "WHERE status <> 'failed' OR created_at > NOW() - INTERVAL '1 day'")
            rows = cur.fetchall()
    open_projects = {p["project_id"] for p in packs if p["licence_class"] in ARCHIVABLE_CLASSES}

    def reoffer(r) -> bool:
        if r["status"] != "skipped":
            return False
        note = r["note"] or ""
        if "no open licence" in note and NON_COMMERCIAL_WEIGHED not in note:
            return True
        return (r["project_id"] in open_projects
                and (r["licence"] or "unknown").lower() in ("unknown", "none", "")
                and PROJECT_LICENCE_WEIGHED not in note)

    done = {(r["project_id"], r["source_uri"], r["revision"]) for r in rows if not reoffer(r)}
    pending = []
    for pack in packs:
        content = pack["content"] or {}
        origins = [u for u in [pack["repository"], *(pack["source_uris"] or [])]
                   if isinstance(u, str) and u.startswith("https://")]
        project_licence = (pack["project_licence"] if pack["project_id"] in open_projects
                           else None)
        items = [("git", r.get("url"), r.get("commit") or "", r.get("licence"))
                 for r in content.get("repositories") or []]
        items += [("file", f.get("uri"), "", f.get("licence"))
                  for f in content.get("files") or []]
        for kind, uri, revision, licence in items:
            if not uri or (pack["project_id"], uri, revision) in done:
                continue
            done.add((pack["project_id"], uri, revision))
            pending.append({"project_id": pack["project_id"], "code": pack["code"],
                            "kind": kind, "source_uri": uri, "revision": revision,
                            "licence": licence or "unknown",
                            "project_licence": project_licence, "project_origins": origins})
            if len(pending) >= limit:
                return pending
    return pending


@app.post("/archives")
def record_archive(item: ArchiveRecord):
    """Record the outcome of archiving one design source."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO design_archives (project_id, source_uri, kind, revision,
                    resolved_revision, licence, status, path, bytes, sha256, note)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (project_id, source_uri, revision) DO UPDATE SET
                    resolved_revision = EXCLUDED.resolved_revision,
                    licence = EXCLUDED.licence, status = EXCLUDED.status,
                    path = EXCLUDED.path, bytes = EXCLUDED.bytes,
                    sha256 = EXCLUDED.sha256, note = EXCLUDED.note,
                    created_at = NOW()
                RETURNING id, status;
                """,
                (item.project_id, item.source_uri, item.kind, item.revision,
                 item.resolved_revision, item.licence, item.status, item.path,
                 item.bytes, item.sha256, item.note),
            )
            result = cur.fetchone()
        conn.commit()
    return result


#: Public archives (section 4c): a repository goes to Software Heritage,
#: a file or page to the Wayback Machine.
PRESERVATION_SERVICE = "CASE WHEN {kind} = 'git' THEN 'software-heritage' ELSE 'wayback' END"


@app.get("/preservation/pending")
def preservation_pending(limit: int = 20):
    """Design sources (every source the archiver has seen, and the
    repositories of projects with a design section) due a public-archive
    check: never checked, a save requested over 6 hours ago, a failure
    over a day ago, or held but last checked over 90 days ago. Sources
    with no local copy come first, since a public archive is all that
    keeps them."""
    service = PRESERVATION_SERVICE.format(kind="d.kind")
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                WITH sources AS (
                    (SELECT DISTINCT ON (source_uri) source_uri, kind,
                            COALESCE(resolved_revision, NULLIF(revision, '')) AS revision,
                            status <> 'archived' AS at_risk
                     FROM design_archives ORDER BY source_uri, created_at DESC)
                    UNION ALL
                    (SELECT DISTINCT ON (sc.repository) sc.repository, 'git', NULL, TRUE
                     FROM source_checks sc
                     WHERE sc.repository LIKE 'https://%%'
                       AND EXISTS (SELECT 1 FROM build_packs b WHERE b.project_id = sc.project_id
                                   AND b.section = 'design')
                     ORDER BY sc.repository, sc.checked_at DESC)
                ), d AS (
                    SELECT DISTINCT ON (source_uri) * FROM sources
                    ORDER BY source_uri, revision NULLS LAST, at_risk
                )
                SELECT d.source_uri, d.kind, d.revision, {service} AS service,
                       p.status AS last_status, p.reference AS last_reference
                FROM d LEFT JOIN design_preservation p
                  ON p.source_uri = d.source_uri AND p.service = {service}
                WHERE p.id IS NULL
                   OR (p.status = 'requested' AND p.checked_at < NOW() - INTERVAL '6 hours')
                   OR (p.status = 'failed' AND p.checked_at < NOW() - INTERVAL '1 day')
                   OR (p.status = 'held' AND p.checked_at < NOW() - INTERVAL '90 days')
                ORDER BY (p.id IS NOT NULL), d.at_risk DESC, d.source_uri
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall()


@app.post("/preservation")
def record_preservation(item: PreservationRecord):
    """Record a public archive's copy of a design source. A copy already
    held stays recorded when a later check fails or is only requested."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO design_preservation (source_uri, service, status, reference,
                                                 captured_at, note)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (source_uri, service) DO UPDATE SET
                    status = CASE WHEN design_preservation.status = 'held'
                                   AND EXCLUDED.status <> 'held'
                                  THEN 'held' ELSE EXCLUDED.status END,
                    reference = CASE WHEN design_preservation.status = 'held'
                                      AND EXCLUDED.status <> 'held'
                                     THEN design_preservation.reference
                                     ELSE EXCLUDED.reference END,
                    captured_at = CASE WHEN design_preservation.status = 'held'
                                        AND EXCLUDED.status <> 'held'
                                       THEN design_preservation.captured_at
                                       ELSE EXCLUDED.captured_at END,
                    note = EXCLUDED.note, checked_at = NOW()
                RETURNING id, status, reference;
                """,
                (item.source_uri, item.service, item.status, item.reference,
                 item.captured_at, item.note or None),
            )
            result = cur.fetchone()
        conn.commit()
    return result


#: A project's sources are checked again after this many days.
CHECK_EVERY_DAYS = 14


@app.get("/checks/pending")
def checks_pending(limit: int = 20):
    """Projects whose sources are due a check (never checked, or not for
    CHECK_EVERY_DAYS), most advanced first, with the URLs to check and the
    licences reported for them (build pack design section, archives)."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT p.id, p.code, p.name, p.source_uris
                FROM projects p
                LEFT JOIN LATERAL (SELECT max(checked_at) AS at FROM source_checks
                                   WHERE project_id = p.id) c ON TRUE
                WHERE c.at IS NULL OR c.at < NOW() - make_interval(days => %s)
                ORDER BY c.at NULLS FIRST, p.status = 'active' DESC,
                         p.score DESC NULLS LAST, p.id
                LIMIT %s
                """,
                (CHECK_EVERY_DAYS, max(1, min(limit, 100))),
            )
            projects = cur.fetchall()
            for p in projects:
                cur.execute(
                    "SELECT content FROM build_packs WHERE project_id = %s AND section = 'design' "
                    "ORDER BY created_at DESC, id DESC LIMIT 1", (p["id"],))
                design = (cur.fetchone() or {}).get("content") or {}
                p["reported"] = [{"url": r.get("url"), "licence": r.get("licence")}
                                 for r in design.get("repositories") or [] if r.get("url")]
                cur.execute(
                    "SELECT source_uri AS url, licence FROM design_archives "
                    "WHERE project_id = %s AND licence IS NOT NULL AND licence <> 'unknown'",
                    (p["id"],))
                p["reported"] += cur.fetchall()
                p["urls"] = list(dict.fromkeys(
                    [u for u in p.pop("source_uris") or [] if isinstance(u, str)]
                    + [r["url"] for r in p["reported"]]))[:20]
    return projects


@app.post("/projects/{project_id}/check")
def record_check(project_id: int, item: SourceCheck):
    """Record a source check. A licence the maintainer set by hand (its
    licence_source starts with "maintainer") is kept by later automatic
    checks, which still record links and activity: the checker reads only
    the first repository a project names, which can be an accessory's."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM projects WHERE id = %s", (project_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="no such project")
            cur.execute("SELECT licence, licence_class, licence_source FROM source_checks "
                        "WHERE project_id = %s ORDER BY checked_at DESC, id DESC LIMIT 1", (project_id,))
            last = cur.fetchone()
            if (last and (last["licence_source"] or "").startswith("maintainer")
                    and not (item.licence_source or "").startswith("maintainer")):
                item = item.model_copy(update={k: last[k] for k in
                                               ("licence", "licence_class", "licence_source")})
            cur.execute(
                """
                INSERT INTO source_checks (project_id, links, licence, licence_class,
                    licence_source, repository, last_activity, archived)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, licence_class, checked_at
                """,
                (project_id, Jsonb([link.model_dump() for link in item.links]), item.licence,
                 item.licence_class, item.licence_source, item.repository,
                 item.last_activity, item.archived),
            )
            result = cur.fetchone()
        conn.commit()
    return result


def _counts(cur, query: str) -> dict[str, int]:
    cur.execute(query)
    return {row["key"]: row["n"] for row in cur.fetchall()}


@app.get("/summary")
def summary():
    """Stage counts for an operator overview: the research pipeline from
    need categories to findings, and the job queue. Read-only."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    (SELECT count(*) FROM need_categories) AS need_categories,
                    (SELECT count(DISTINCT category_id) FROM projects
                       WHERE category_id IS NOT NULL) AS categories_with_candidates,
                    (SELECT count(*) FROM projects) AS projects,
                    (SELECT count(DISTINCT project_id) FROM assessments) AS assessed,
                    (SELECT count(*) FROM questions) AS questions,
                    (SELECT count(*) FROM findings) AS findings,
                    (SELECT count(*) FROM evidence) AS evidence,
                    (SELECT count(DISTINCT category_id) FROM need_briefs) AS briefed,
                    (SELECT count(*) FROM reviews) AS reviews,
                    (SELECT count(DISTINCT project_id) FROM build_packs) AS build_packs,
                    (SELECT count(*) FROM design_archives
                       WHERE status = 'archived') AS archived_designs,
                    (SELECT count(*) FROM jobs WHERE status = 'completed'
                       AND completed_at > NOW() - INTERVAL '24 hours') AS jobs_completed_24h,
                    (SELECT count(*) FROM jobs WHERE status = 'failed'
                       AND completed_at > NOW() - INTERVAL '24 hours') AS jobs_failed_24h
                """
            )
            totals = cur.fetchone()
            projects = _counts(cur, "SELECT status AS key, count(*) AS n FROM projects GROUP BY 1")
            questions = _counts(cur, "SELECT status AS key, count(*) AS n FROM questions GROUP BY 1")
            decisions = _counts(cur, "SELECT decision AS key, count(*) AS n FROM decisions GROUP BY 1")
            cur.execute(
                "SELECT job_type, status, count(*) AS n FROM jobs GROUP BY 1, 2 ORDER BY 1, 2"
            )
            jobs: dict[str, dict[str, int]] = {}
            for row in cur.fetchall():
                jobs.setdefault(row["job_type"], {})[row["status"]] = row["n"]
    return {
        "pipeline": {
            "need_categories": totals["need_categories"],
            "briefed_categories": totals["briefed"],
            "categories_with_candidates": totals["categories_with_candidates"],
            "candidates": totals["projects"],
            "assessed": totals["assessed"],
            "admitted": projects.get("active", 0),
            "questions": totals["questions"],
            "findings": totals["findings"],
            "evidence": totals["evidence"],
            "reviews": totals["reviews"],
            "build_packs": totals["build_packs"],
            "completed": projects.get("completed", 0),
            "archived_designs": totals["archived_designs"],
        },
        "projects_by_status": projects,
        "questions_by_status": questions,
        "decisions": decisions,
        "jobs": jobs,
        "jobs_completed_24h": totals["jobs_completed_24h"],
        "jobs_failed_24h": totals["jobs_failed_24h"],
    }


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------

@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    """One job in full."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM jobs WHERE id = %s", (job_id,))
            job = cur.fetchone()
    if job is None:
        raise HTTPException(status_code=404, detail="no such job")
    return job


@app.get("/jobs")
def get_jobs(brief: bool = False, project_id: int | None = None):
    """Every job, oldest first, or one project's. ``brief`` leaves out
    input, output and error: the Apollo console counts jobs per project and
    reads one project's in full, and the full list passed 50 MB in
    December 2026."""
    payload = "" if brief else "input, output, error,"
    where = "WHERE project_id = %(p)s" if project_id is not None else ""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT
                    id,
                    project_id,
                    question_id,
                    job_type,
                    worker,
                    status,
                    priority,
                    attempts,
                    lease_until,
                    {payload}
                    created_at,
                    started_at,
                    completed_at
                FROM jobs
                {where}
                ORDER BY id;
                """,
                {"p": project_id},
            )

            return cur.fetchall()


@app.post("/jobs")
def create_job(item: JobCreate):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (
                    project_id,
                    question_id,
                    job_type,
                    worker,
                    priority,
                    input
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    project_id,
                    question_id,
                    job_type,
                    worker,
                    status,
                    priority,
                    attempts,
                    input,
                    created_at;
                """,
                (
                    item.project_id,
                    item.question_id,
                    item.job_type,
                    item.worker,
                    item.priority,
                    Jsonb(item.input),
                ),
            )

            result = cur.fetchone()

        conn.commit()

    return result


# ---------------------------------------------------------------------------
# Monthly catalogue audit and gap analysis (policy section 4j; audit.py)
# ---------------------------------------------------------------------------


def _audit_catalogue(cur, month: str | None = None) -> list:
    """One catalogue-audit job a month, once enough projects are screened."""
    month = month or modular.month()
    key = f"{audit.AUDIT}:{month}"
    cur.execute("SELECT count(DISTINCT project_id) AS n FROM assessments")
    if cur.fetchone()["n"] < audit.MIN_ASSESSED or _unit_exists(cur, key):
        return []
    cur.execute(
        """
        SELECT c.id, c.layer, c.name, COALESCE(c.track, 'need') AS track, c.solved_at,
               COALESCE(c.track = 'need' AND c.layer = ANY(%s), FALSE) AS focus,
               b.brief, g.requirements AS progress
        FROM need_categories c
        LEFT JOIN LATERAL (SELECT brief FROM need_briefs WHERE category_id = c.id
                           ORDER BY created_at DESC, id DESC LIMIT 1) b ON TRUE
        LEFT JOIN LATERAL (SELECT requirements FROM need_progress WHERE category_id = c.id
                           ORDER BY created_at DESC, id DESC LIMIT 1) g ON TRUE
        WHERE COALESCE(c.track, 'need') <> 'retired'
        ORDER BY c.layer NULLS LAST, c.name
        """,
        (list(research.DISCOVERY_LAYERS),),
    )
    rows = cur.fetchall()
    cur.execute("SELECT category_id, status, count(*) AS n FROM projects "
                "WHERE status <> 'merged' GROUP BY 1, 2")
    counts: dict = {}
    for r in cur.fetchall():
        counts.setdefault(r["category_id"], {})[r["status"]] = r["n"]
    categories = [{
        "name": r["name"], "layer": r["layer"], "track": r["track"], "in_focus": r["focus"],
        "requirements": [_clip(t, 120) for t in ((r["brief"] or {}).get("requirements")
                                                 or [])[:6]],
        "status": _need_status(r["solved_at"], r["progress"]),
        "levels": [p.get("level") for p in r["progress"] or []],
        "projects": counts.get(r["id"], {}),
    } for r in rows]
    projects = [{"name": p["name"], "category": p["category"], "status": p["status"],
                 "licence_class": p["licence_class"], "summary": _clip(p["summary"], 100)}
                for p in _projects_digest(cur, limit=250)]
    cur.execute("SELECT code, name, status FROM standards WHERE status <> 'rejected' "
                "ORDER BY code")
    standards = cur.fetchall()
    cur.execute("SELECT code, name, domain FROM modules ORDER BY domain, code")
    modules = cur.fetchall()
    cur.execute("SELECT id, title, category_name AS category, action, status FROM audit_gaps "
                "WHERE status <> 'closed' ORDER BY id")
    gaps = cur.fetchall()
    job = _enqueue(cur, unit_key=key, job_type=audit.AUDIT, priority=audit.AUDIT_PRIORITY,
                   payload=audit.audit_input(categories, projects, standards, modules, gaps,
                                             library.audit_summary(cur)))
    return [job] if job else []


def _store_audit(cur, job, result, summary: str) -> dict:
    """Record the month's audit and its gaps (each matched to its category
    by name where it names an existing one), and close the earlier gaps the
    audit found covered."""
    month = (job.get("unit_key") or "").rsplit(":", 1)[-1] or modular.month()
    cur.execute("INSERT INTO catalogue_audits (month, summary, job_id) VALUES (%s, %s, %s) "
                "RETURNING id", (month, _clip(summary, 3000), job["id"]))
    audit_id = cur.fetchone()["id"]
    cur.execute("SELECT id, lower(name) AS name FROM need_categories")
    by_name = {r["name"]: r["id"] for r in cur.fetchall()}
    for gap in result.gaps:
        cur.execute(
            "INSERT INTO audit_gaps (audit_id, title, kind, category_id, category_name, "
            "reference, detail, severity, action, focus) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (audit_id, gap.title, gap.kind, by_name.get(gap.category.strip().lower()),
             gap.category, gap.reference, gap.detail, gap.severity, gap.action, gap.focus))
    cur.execute("UPDATE audit_gaps SET status = 'closed', closed_by = %s "
                "WHERE id = ANY(%s) AND status IN ('proposed', 'approved') AND audit_id <> %s "
                "RETURNING id", (audit_id, result.closed, audit_id))
    closed = len(cur.fetchall())
    return {"audit": audit_id, "gaps": len(result.gaps), "closed": closed}


@app.get("/gaps")
def get_gaps():
    """Catalogue gaps from the monthly audits, newest first, with the
    maintainer's decision (``status``: proposed, approved, rejected or
    closed) and, for an acted discover gap, its discovery job's status."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT g.id, g.title, g.kind, g.category_id, g.category_name AS category,
                       g.reference, g.detail, g.severity, g.action, g.focus, g.status,
                       g.decision_note, g.decided_at, g.created_at, a.month,
                       (SELECT j.status FROM jobs j WHERE j.unit_key =
                        'candidate-discovery:gap:' || g.id) AS discovery
                FROM audit_gaps g JOIN catalogue_audits a ON a.id = g.audit_id
                ORDER BY g.created_at DESC, g.id DESC
                """
            )
            return cur.fetchall()


@app.get("/audits")
def get_audits():
    """Catalogue audits, newest first, with gap counts by status."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT a.id, a.month, a.summary, a.created_at,
                       (SELECT jsonb_object_agg(status, n) FROM (
                           SELECT status, count(*) AS n FROM audit_gaps
                           WHERE audit_id = a.id GROUP BY status) s) AS gaps
                FROM catalogue_audits a ORDER BY a.created_at DESC, a.id DESC
                """
            )
            return cur.fetchall()


@app.post("/gaps/{gap_id}/decision", dependencies=MAINTAINER)
def decide_gap(gap_id: int, item: Decision):
    """The maintainer acts on a gap (approved), ignores it (rejected) or
    reopens it (proposed). Acting on a discover gap in an existing category
    queues a candidate-discovery job focused on the gap."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM audit_gaps WHERE id = %s FOR UPDATE", (gap_id,))
            gap = cur.fetchone()
            if gap is None:
                raise HTTPException(status_code=404, detail="not found")
            if gap["status"] == "closed":
                raise HTTPException(status_code=409, detail="gap is closed")
            cur.execute("UPDATE audit_gaps SET status = %s, decision_note = %s, "
                        "decided_at = NOW() WHERE id = %s",
                        (item.decision, item.note or None, gap_id))
            job = category = None
            if item.decision == "approved" and gap["action"] == "discover" and gap["category_id"]:
                # Discovery runs for a need category only, never a technical
                # domain or a retired category (taxonomy directive 2026-12-14).
                cur.execute("SELECT id, layer, name, scope, track FROM need_categories "
                            "WHERE id = %s AND track = 'need'", (gap["category_id"],))
                category = cur.fetchone()
            if category is not None:
                known = _known_names(cur, category["id"])
                payload = {"category_id": category["id"],
                           **research.discovery_input(category, known,
                                                      _latest_brief(cur, category["id"]))}
                job = _enqueue(cur, unit_key=f"{research.DISCOVERY}:gap:{gap_id}",
                               job_type=research.DISCOVERY,
                               priority=audit.DISCOVERY_PRIORITY,
                               payload=audit.focused_discovery(payload, gap))
        conn.commit()
    return {"id": gap_id, "status": item.decision, "discovery_job": job["id"] if job else None}


# ---------------------------------------------------------------------------
# Civilisation Capability Graph (policy section 4k; graph.py)
# ---------------------------------------------------------------------------

@app.post("/graph/updates")
def graph_update(item: graph.GraphUpdate, request: Request):
    """A candidate graph update: sources, needs, capabilities, their links
    and dependencies, implementations, relations between technologies,
    design revisions and assessments, referenced by code. Candidates are
    created or replaced; decided records are kept and only gain assessments.
    Items that cannot be placed are listed in ``skipped`` rather than
    failing the whole update. Posting as the maintainer needs the
    maintainer token."""
    if item.origin == "maintainer":
        require_maintainer(request)
    with db() as conn:
        with conn.cursor() as cur:
            result = graph.apply_update(cur, item)
        conn.commit()
    return result


@app.get("/graph/updates")
def graph_updates(limit: int = 50):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, origin, proposed_by, job_id, agent_run, summary, counts, "
                        "created_at FROM graph_updates ORDER BY id DESC LIMIT %s",
                        (max(1, min(limit, 500)),))
            return cur.fetchall()


@app.get("/graph/needs")
def graph_needs():
    with db() as conn:
        with conn.cursor() as cur:
            return graph.list_needs(cur)


@app.get("/graph/needs/{need_id}")
def graph_need(need_id: int, max_bootstrap: int | None = None):
    """A need with the capabilities it requires, their implementations and
    the gaps; ``max_bootstrap`` (0-7) counts only implementations
    buildable at that bootstrap level."""
    if max_bootstrap is not None and not 0 <= max_bootstrap <= 7:
        raise HTTPException(status_code=422, detail="max_bootstrap is 0 to 7")
    with db() as conn:
        with conn.cursor() as cur:
            result = graph.need_detail(cur, need_id, max_bootstrap)
    if result is None:
        raise HTTPException(status_code=404, detail="not found")
    return result


@app.get("/graph/capabilities")
def graph_capabilities():
    with db() as conn:
        with conn.cursor() as cur:
            return graph.list_capabilities(cur)


@app.get("/graph/capabilities/{capability_id}")
def graph_capability(capability_id: int):
    with db() as conn:
        with conn.cursor() as cur:
            result = graph.capability_detail(cur, capability_id)
    if result is None:
        raise HTTPException(status_code=404, detail="not found")
    return result


@app.get("/graph/sources")
def graph_sources():
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM graph_sources ORDER BY key")
            return cur.fetchall()


@app.get("/graph/reviews")
def graph_reviews(limit: int = 100):
    """Independent reviews of safety-critical and medical candidates,
    newest first, with the record each one checked."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT r.*, COALESCE(n.code, c.code, i.code) AS code, "
                "COALESCE(n.revision, c.revision, i.revision) AS current_revision "
                "FROM graph_reviews r "
                "LEFT JOIN needs n ON r.subject_type = 'need' AND n.id = r.subject_id "
                "LEFT JOIN capabilities c ON r.subject_type = 'capability' AND c.id = r.subject_id "
                "LEFT JOIN implementations i ON r.subject_type = 'implementation' "
                "AND i.id = r.subject_id ORDER BY r.created_at DESC, r.id DESC LIMIT %s",
                (max(1, min(limit, 500)),))
            return cur.fetchall()


@app.post("/packs/reviews/requests")
def request_pack_review(item: packs.ReviewRequest):
    """Queue an independent review of one engineering pack revision (Rev 2,
    section 8). The maintainer sends the pack's text files and its check
    report; the same manifest is reviewed once (send a changed pack, with
    its new manifest hash, for a new review)."""
    key = packs.unit_key(item)
    with db() as conn:
        with conn.cursor() as cur:
            earlier = None
            if item.supplement_of is not None:
                # A supplemental review names the earlier review and the points to check;
                # it does not go over the whole pack again (follow-up audit 2026-12-22).
                if not item.focus:
                    raise HTTPException(status_code=422,
                                        detail="a supplemental review names what to check in focus")
                cur.execute("SELECT id, recommendation, summary, findings, unchecked FROM pack_reviews "
                            "WHERE id = %s AND pack_id = %s AND revision = %s",
                            (item.supplement_of, item.pack_id, item.revision))
                earlier = cur.fetchone()
                if earlier is None:
                    raise HTTPException(status_code=404, detail="no such review of this pack revision")
            lines, rechecked = _pack_rechecks(cur, item)
            if lines:
                item.focus = [*item.focus, *lines]
            payload = packs.review_input(item, earlier)
            if rechecked:
                payload["recheck_findings"] = rechecked
            job = _enqueue(cur, unit_key=key, job_type=packs.REVIEW,
                           priority=packs.REVIEW_PRIORITY,
                           payload=payload, worker=item.worker)
            if job is None:
                cur.execute("SELECT id, job_type, unit_key, priority, status FROM jobs "
                            "WHERE unit_key = %s", (key,))
                existing = cur.fetchone()
                if existing is None:
                    raise HTTPException(status_code=409, detail="pack-review jobs are paused")
                return {"queued": False, "job": existing}
        conn.commit()
    return {"queued": True, "job": job}


def _article_technology(cur, code: str) -> dict:
    cur.execute("SELECT t.*, c.code AS capability_code, c.name AS capability_name, "
                "c.purpose AS capability_purpose FROM implementations t "
                "JOIN capabilities c ON c.id = t.capability_id "
                "WHERE t.code = %s AND t.kind = 'technology' AND t.status <> 'rejected'", (code,))
    tech = cur.fetchone()
    if tech is None:
        raise HTTPException(status_code=404, detail="no such technology")
    return tech


@app.get("/articles/{code}/material")
def article_material(code: str):
    """What Applied Commons holds on a technology for its article: its sourced claims and findings."""
    with db() as conn:
        with conn.cursor() as cur:
            return articles.material(cur, _article_technology(cur, code))


@app.post("/articles/{code}/corrections")
def request_article_correction(code: str, item: articles.QaReview):
    """Queue the correction of a published article by the findings of its review (maintainer
    2026-12-29: Qwen writes, Mistral checks once a day). One text is corrected once; an article
    corrected articles.CORRECTIONS times in articles.CORRECTION_DAYS days waits for the maintainer."""
    key = articles.correction_key(code, item.article)
    with db() as conn:
        with conn.cursor() as cur:
            tech = _article_technology(cur, code)
            cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
            existing = cur.fetchone()
            if existing:
                return {"queued": False, "job": existing, "reason": "this text has its correction"}
            cur.execute("SELECT count(*) AS n FROM jobs WHERE unit_key LIKE %s "
                        "AND created_at > now() - make_interval(days => %s)",
                        (f"{articles.KEY}:{code}:qa-%", articles.CORRECTION_DAYS))
            if cur.fetchone()["n"] >= articles.CORRECTIONS:
                return {"queued": False, "job": None,
                        "reason": f"corrected {articles.CORRECTIONS} times already: for the maintainer"}
            try:
                payload = articles.correction_input(cur, articles.material(cur, tech), item)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            job = _enqueue(cur, unit_key=key, job_type=research.BUILD_PACK, priority=articles.PRIORITY,
                           payload=json.loads(json.dumps({**payload, "ranked_capability": tech["capability_code"]},
                                                         default=str)))
            if job is None:
                raise HTTPException(status_code=409, detail="build-pack jobs are paused")
        conn.commit()
    return {"queued": True, "job": job}


@app.post("/packs/drafts/requests", dependencies=MAINTAINER)
def request_pack_draft(item: packs.DraftRequest):
    """Queue one stage of drafting a pack revision in the Rev 2 format: a
    build-pack job carrying the stage's files from a released pack as the
    template, what AC knows about the design, and the revision's accepted
    earlier stages. The same request is queued once; a redraft carries the
    review findings and the previous draft, so it is a new request."""
    key = packs.draft_key(item)
    with db() as conn:
        with conn.cursor() as cur:
            if item.project_id is not None:
                cur.execute("SELECT 1 FROM projects WHERE id = %s", (item.project_id,))
                if cur.fetchone() is None:
                    raise HTTPException(status_code=404, detail="no such project")
            job = _enqueue(cur, unit_key=key, job_type=research.BUILD_PACK,
                           priority=packs.DRAFT_PRIORITY, payload=packs.draft_input(item),
                           project_id=item.project_id)
            if job is None:
                cur.execute("SELECT id, job_type, unit_key, priority, status FROM jobs "
                            "WHERE unit_key = %s", (key,))
                return {"queued": False, "job": cur.fetchone()}
            verification = None
            material = _material_findings(item.brief)
            if material:
                note = f"material to pack {item.pack_id} revision {item.revision} (draft job {job['id']})"
                verification = _queue_verifications(cur, material[:MATERIAL_VERIFY], note)
                if material[MATERIAL_VERIFY:]:
                    more = _queue_verifications(cur, material[MATERIAL_VERIFY:], note,
                                                research.VERIFY_OVERFLOW_PRIORITY)
                    verification = {"jobs": verification["jobs"] + more["jobs"],
                                    "skipped": verification["skipped"] + more["skipped"]}
        conn.commit()
    return {"queued": True, "job": job, **({"verification": verification} if verification else {})}


@app.get("/packs/reviews")
def pack_reviews(pack_id: str | None = None, revision: str | None = None, limit: int = 50):
    """Independent reviews of engineering pack revisions, newest first."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM pack_reviews WHERE (%s::text IS NULL OR pack_id = %s) "
                "AND (%s::text IS NULL OR revision = %s) ORDER BY created_at DESC, id DESC LIMIT %s",
                (pack_id, pack_id, revision, revision, max(1, min(limit, 200))))
            return cur.fetchall()


def _review_graph(cur, budget: int) -> list:
    """A graph-review job for each safety-critical or medical candidate
    without a review of its current revision (section 4k). A capability among
    them whose review recommends revise gets a correcting review, up to
    CORRECTION_LIMIT, one for each review, and its corrected revision a review
    of what changed by another run (maintainer 2026-12-29). Approval stays the
    maintainer's."""
    created = []
    for row, latest in graph.capabilities_to_correct(cur):
        if len(created) >= budget:
            break
        key = f"{graph.REVIEW}:capability:{row['id']}:{row['revision']}:correct-{latest['id']}"
        if _unit_exists(cur, key) or _corrections(cur, row["id"], "capability") >= CORRECTION_LIMIT:
            continue
        job = _enqueue(cur, unit_key=key, job_type=graph.REVIEW,
                       priority=graph.CAPABILITY_PRIORITY,
                       payload={**_review_again_input(cur, "capability", row, latest, True),
                                **_CAPABILITY_CYCLE})
        if job:
            created.append(job)
    for kind, row in graph.review_due(cur):
        if len(created) >= budget:
            break
        key = f"{graph.REVIEW}:{kind}:{row['id']}:{row['revision']}"
        if _unit_exists(cur, key):
            continue
        corrected = (graph.latest_review(cur, kind, row["id"])
                     if kind == "capability" and _corrected_since(cur, row) else None)
        job = _enqueue(cur, unit_key=key, job_type=graph.REVIEW,
                       priority=graph.CAPABILITY_PRIORITY if corrected else graph.REVIEW_PRIORITY,
                       payload=({**_review_again_input(cur, kind, row, corrected, False),
                                 **_CAPABILITY_CYCLE} if corrected
                                else graph.review_input(cur, kind, row)))
        if job:
            created.append(job)
    return created


#: Graph reviews are paused but for those the maintainer focuses; this cycle is.
_CAPABILITY_CYCLE = {"maintainer_focus": {
    "focus": "capability correction", "pick": False,
    "note": "Safety-critical capability records are corrected and reviewed again until a review "
            "recommends approve or the corrections run out (maintainer 2026-12-29)."}}


def _corrected_since(cur, row: dict) -> bool:
    """Whether the record's last change was a correcting review's."""
    cur.execute("SELECT 1 FROM graph_updates WHERE id = %s AND payload->>'corrected' = %s",
                (row.get("update_id"), row["code"]))
    return cur.fetchone() is not None


class AdmissionLock(BaseModel):
    lock: bool
    reason: str = Field(min_length=3, max_length=2000)
    #: When a lock starts (default now); it lapses graph.LOCK_MONTHS later.
    starts: datetime | None = None
    decided_by: str = Field(default="maintainer", min_length=3, max_length=200)


def _lock_state(cur) -> dict:
    state = graph.admission_lock(cur)
    return {"locked": bool(state and state["live"]), "months": graph.LOCK_MONTHS, **(state or {})}


@app.get("/graph/admission-lock")
def graph_admission_lock():
    """The technology admission lock (maintainer 2026-12-27): whether it
    stands, since when, until when and why."""
    with db() as conn:
        with conn.cursor() as cur:
            return _lock_state(cur)


@app.post("/graph/admission-lock", dependencies=MAINTAINER)
def set_graph_admission_lock(item: AdmissionLock):
    """Set the admission lock (it lapses after graph.LOCK_MONTHS) or lift it."""
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO decisions (project_id, decision, rationale, author, policy_revision, "
                        "created_at) VALUES (NULL, %s, %s, %s, %s, COALESCE(%s, NOW()))",
                        (graph.LOCK if item.lock else graph.UNLOCK, item.reason, item.decided_by,
                         "Phase 2 development instruction 2026-12-27, section 3", item.starts))
            state = _lock_state(cur)
        conn.commit()
    return state


@app.get("/graph/export")
def graph_export(candidates: bool = False):
    """The approved graph (with candidates if asked) as one document that
    is readable without Applied Commons (offline package, section 35)."""
    with db() as conn:
        with conn.cursor() as cur:
            return graph.export(cur, candidates)


@app.get("/graph/pathways/starts")
def graph_pathway_starts():
    """The generic starting configurations (maintainer 2026-12-27)."""
    return pathways.starts()


@app.get("/graph/pathways")
def graph_pathways(start: str = "agricultural", have: str | None = None):
    """Manufacturing pathways (maintainer 2026-12-27, Phase 2): the designs
    buildable from a starting configuration, or from the technologies listed
    in ``have`` (comma-separated), step by step, with what each uses,
    provides and enables; those out of reach and what they miss; groups that
    need each other with no way in; designs with no manufacturing recorded;
    and the parts that come from outside."""
    if have:
        techs = [t.strip() for t in have.split(",") if t.strip()]
    else:
        techs = pathways.start_technologies(start)
        if techs is None:
            raise HTTPException(status_code=404, detail=f"no starting configuration {start!r}")
    with db() as conn:
        with conn.cursor() as cur:
            out = pathways.plan(cur, techs)
    return {"start": None if have else start, **out}


@app.get("/graph/implementations/{code}/manufacturing")
def graph_manufacturing(code: str):
    """What a technology or design is made with (by route), made of, operated
    with and maintained with, and what it enables and supplies."""
    with db() as conn:
        with conn.cursor() as cur:
            out = pathways.of_record(cur, code)
    if out is None:
        raise HTTPException(status_code=404, detail="no such technology or design")
    return out


@app.get("/graph/implementations/{code}/knowledge")
def graph_implementation_knowledge(code: str):
    """What applies to a technology, design or reference: its own knowledge
    and what it inherits from the technologies it realises, specialises,
    contains or depends on, each item with its path, applicability and
    sources (knowledge.py)."""
    with db() as conn:
        with conn.cursor() as cur:
            row = knowledge.implementation_row(cur, code=code)
            if row is None:
                raise HTTPException(status_code=404, detail="not found")
            return knowledge.of_implementation(cur, row)


@app.get("/graph/capabilities/{code}/knowledge")
def graph_capability_knowledge(code: str):
    """A capability's own knowledge and that of the technologies that
    provide it."""
    with db() as conn:
        with conn.cursor() as cur:
            row = knowledge.capability_row(cur, code=code)
            if row is None:
                raise HTTPException(status_code=404, detail="not found")
            return knowledge.of_capability(cur, row)


@app.get("/graph/knowledge")
def graph_knowledge(kind: str = "technology", own: int = 8, each: int = 4):
    """The knowledge of every live record of one kind, by code, trimmed for
    pages: the first items of each list, with the totals."""
    if kind not in graph.KINDS:
        raise HTTPException(status_code=422, detail=f"kind is one of {list(graph.KINDS)}")
    own, each = max(0, min(own, 50)), max(0, min(each, 20))
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(knowledge._NODE + "WHERE i.kind = %s AND i.status <> 'rejected' "
                        "ORDER BY i.code", (kind,))
            rows = cur.fetchall()
            return {r["code"]: knowledge.trim(knowledge.of_implementation(cur, r, 400), own, each)
                    for r in rows}


# ---------------------------------------------------------------------------
# Production library (section 4l; library.py): staged beside the canonical
# records, never into them
# ---------------------------------------------------------------------------


class LibraryPackage(BaseModel):
    origin: str = Field(min_length=2, max_length=60)
    version: str = Field(default="", max_length=40)
    package_sha256: str = Field(default="", max_length=64)
    imported_by: str = Field(min_length=2, max_length=200)
    nodes: list[dict[str, Any]] = Field(max_length=20000)
    edges: list[dict[str, Any]] = Field(default_factory=list, max_length=50000)
    baseline_ids: dict[str, str] = Field(default_factory=dict)


class LibraryReview(BaseModel):
    status: str = Field(pattern="^(staged|reviewed|verified|rejected)$")
    note: str = Field(min_length=3, max_length=4000)
    decided_by: str = Field(min_length=2, max_length=200)
    evidence: list[dict[str, Any]] = Field(default_factory=list, max_length=50)


class LibraryResearchIn(library.ResearchResult):
    """Research recorded by hand, by a person or an assistant session."""
    task_key: str = Field(min_length=3, max_length=500)
    assessor: str = Field(min_length=3, max_length=200)


def _library_backlog(cur) -> list:
    """Design-audit backlog designs enter the catalogue as maintainer
    priorities (maintainer decision 2026-10-25), linked to their design."""
    cur.execute("SELECT id, name FROM need_categories WHERE track <> 'retired'")
    categories = {r["name"]: r["id"] for r in cur.fetchall()}
    cur.execute("SELECT name, layer FROM need_categories")
    layers = {r["name"]: r["layer"] for r in cur.fetchall()}
    added = []
    for d in library.backlog_designs_without_project(cur):
        name = next((c for c in map(research.current_category, d["categories"])
                     if c in categories), None)
        if name is None:
            continue
        cid = categories[name]
        code = f"c{cid}-{research.slug(d['name'])}"
        cur.execute(
            """
            INSERT INTO projects (code, name, maslow_level, domain, status, category_id, summary,
                                  source_uris, priority, priority_note, prioritised_at)
            VALUES (%s, %s, %s, %s, 'candidate', %s, %s, %s, TRUE, %s, NOW())
            ON CONFLICT DO NOTHING RETURNING id
            """,
            (code, d["name"], layers.get(name), name, cid, d["summary"],
             Jsonb(d["source_uris"]), f"maintainer priority 2026-10-25: {d['note']}"))
        row = cur.fetchone()
        basis, status = "created from the design-audit backlog", "confirmed"
        if row is None:  # already catalogued under this name: a candidate link to review
            cur.execute("SELECT id FROM projects WHERE code = %s OR (category_id = %s AND "
                        "lower(name) = lower(%s))", (code, cid, d["name"]))
            row = cur.fetchone()
            basis, status = "same name as the backlog design", "candidate"
        if row is None:
            continue
        cur.execute(
            "INSERT INTO library_links (record_id, target_type, target_id, basis, status, "
            "decided_by, decided_at) VALUES (%s, 'project', %s, %s, %s, %s, "
            "CASE WHEN %s = 'confirmed' THEN NOW() END) ON CONFLICT DO NOTHING",
            (d["record_id"], row["id"], basis, status,
             "applied-commons (design-audit backlog)", status))
        added.append({"design": d["design"], "project_id": row["id"], "link": status})
    return added


def _research_library(cur, budget: int) -> list:
    """library-research jobs on open library tasks, within the month's quota."""
    created = []
    for task in library.research_due(cur, budget):
        job = _enqueue(cur, unit_key=f"{library.RESEARCH}:{task['key']}",
                       job_type=library.RESEARCH, priority=library.RESEARCH_PRIORITY,
                       payload=library.research_input(cur, task))
        if job:
            created.append(job)
    return created


@app.post("/library/research")
def library_research_record(item: LibraryResearchIn):
    """Research on a library task recorded by hand: a person or an
    assistant session, named in assessor. Like a research job's, it
    verifies nothing and closes no task."""
    with db() as conn:
        with conn.cursor() as cur:
            result = library.store_research(cur, item.task_key, item, item.assessor)
            if result is None:
                raise HTTPException(status_code=404, detail="no such library task")
            return result


class LibraryDecision(BaseModel):
    status: str = Field(pattern="^(confirmed|rejected|candidate|open|done|dismissed)$")
    note: str = Field(default="", max_length=4000)
    decided_by: str = Field(min_length=2, max_length=200)


@app.post("/library/import")
def library_import(item: LibraryPackage):
    """Stage a production library package (ops/library/import_library.py).
    Idempotent; a package that fails validation writes nothing (422)."""
    with db() as conn:
        with conn.cursor() as cur:
            try:
                return library.run_import(cur, item.model_dump(), item.imported_by)
            except library.PackageError as exc:
                conn.rollback()
                raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/library/export")
def library_export():
    """The staged library, its reviews, links, tasks and assessments."""
    with db() as conn:
        with conn.cursor() as cur:
            return library.export(cur)


@app.get("/library/tasks")
def library_tasks(status: str = "open", kind: str | None = None):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, key, kind, subject, title, detail, priority, status, note "
                        "FROM library_tasks WHERE status = %s AND (%s::text IS NULL OR kind = %s) "
                        "ORDER BY priority, key", (status, kind, kind))
            return cur.fetchall()


class LibraryTaskIn(BaseModel):
    """A research task on a capability map (handovers 2026-12-13): desk
    research for AC's research workers (capability-gap) or observation,
    survey and pilot work for a person (field-work)."""
    key: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9:._-]{2,200}$")
    kind: str = Field(pattern="^(capability-gap|field-work)$")
    subject: str = Field(default="", max_length=300)
    title: str = Field(min_length=3, max_length=500)
    priority: int = Field(default=3, ge=1, le=5)
    detail: dict[str, Any]

    @model_validator(mode="after")
    def _bounded(self):
        missing = [f for f in library.GAP_FIELDS if not self.detail.get(f)]
        if missing:
            raise ValueError(f"task {self.key}: detail needs {', '.join(missing)}")
        deps = self.detail.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            raise ValueError(f"task {self.key}: depends_on is a list of task keys")
        if not isinstance(self.detail.get("active", True), bool):
            raise ValueError(f"task {self.key}: active is true or false")
        return self


class LibraryTasksIn(BaseModel):
    tasks: list[LibraryTaskIn] = Field(min_length=1, max_length=500)
    decided_by: str = Field(min_length=2, max_length=200)


@app.post("/library/tasks")
def library_tasks_open(item: LibraryTasksIn):
    """Open or revise capability-map research tasks, by key. An open task is
    revised (activating it is a revision: detail.active); a closed one is
    kept as decided. A task waits for the tasks in detail.depends_on, which
    must exist or come in the same request and may not form a loop.
    Nothing is written if any task is refused (422)."""
    with db() as conn:
        with conn.cursor() as cur:
            keys = [t.key for t in item.tasks]
            if len(set(keys)) < len(keys):
                raise HTTPException(status_code=422, detail="a task key is given twice")
            cur.execute("SELECT key, kind, detail FROM library_tasks")
            existing = {r["key"]: r for r in cur.fetchall()}
            known = set(existing) | set(keys)
            unknown = sorted({d for t in item.tasks for d in t.detail.get("depends_on", [])}
                             - known)
            if unknown:
                raise HTTPException(status_code=422,
                                    detail=f"depends on no such task: {', '.join(unknown)}")
            waits = {k: list((r["detail"] or {}).get("depends_on") or [])
                     for k, r in existing.items()}
            waits.update({t.key: t.detail.get("depends_on", []) for t in item.tasks})
            loop = graph.requires_cycle([(k, d) for k, ds in waits.items() for d in ds])
            if loop:
                raise HTTPException(status_code=422,
                                    detail="tasks wait on each other: " + " -> ".join(loop))
            clash = [t.key for t in item.tasks
                     if t.key in existing and existing[t.key]["kind"] != t.kind]
            if clash:
                raise HTTPException(status_code=422,
                                    detail=f"key held by a task of another kind: {clash[0]}")
            report = {"opened": 0, "revised": 0, "kept": []}
            for t in item.tasks:
                detail = {**t.detail, "opened_by": item.decided_by}
                cur.execute(
                    """
                    INSERT INTO library_tasks (key, kind, subject, title, detail, priority)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO UPDATE SET subject = EXCLUDED.subject,
                        title = EXCLUDED.title, detail = EXCLUDED.detail,
                        priority = EXCLUDED.priority
                        WHERE library_tasks.status = 'open'
                    RETURNING (xmax = 0) AS inserted
                    """,
                    (t.key, t.kind, t.subject, t.title, Jsonb(detail), t.priority))
                row = cur.fetchone()
                if row is None:
                    report["kept"].append(t.key)
                else:
                    report["opened" if row["inserted"] else "revised"] += 1
            return report


@app.post("/library/records/{key:path}/review", dependencies=MAINTAINER)
def library_review(key: str, item: LibraryReview):
    """A human review of a staged record: reviewed or verified protects it
    from later seeds; verified needs sourced evidence."""
    with db() as conn:
        with conn.cursor() as cur:
            try:
                result = library.review(cur, key, item.status, item.note, item.decided_by,
                                        item.evidence)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            if result is None:
                raise HTTPException(status_code=404, detail="no such library record")
            return result


class LibraryLinkIn(BaseModel):
    """A link the maintainer adds from a library record to a canonical AC
    record, named by its code (a category by its name, a graph source by
    its key)."""
    record: str = Field(min_length=3, max_length=300)
    target_type: str = Field(
        pattern="^(project|capability|category|graph-source|module|standard|implementation)$")
    target: str = Field(min_length=1, max_length=300)
    basis: str = Field(min_length=3, max_length=1000)
    status: str = Field(default="confirmed", pattern="^(candidate|confirmed)$")
    note: str = Field(default="", max_length=4000)
    decided_by: str = Field(min_length=2, max_length=200)


_LINK_TARGETS = {
    "project": "SELECT id FROM projects WHERE code = %s",
    "capability": "SELECT id FROM capabilities WHERE code = %s",
    "category": "SELECT id FROM need_categories WHERE name = %s AND track <> 'retired'",
    "graph-source": "SELECT id FROM graph_sources WHERE key = %s",
    "module": "SELECT id FROM modules WHERE code = %s",
    "standard": "SELECT id FROM standards WHERE code = %s ORDER BY id DESC LIMIT 1",
    "implementation": "SELECT id FROM implementations WHERE code = %s AND status <> 'rejected'",
}


@app.post("/library/links", status_code=201)
def library_link_add(item: LibraryLinkIn, request: Request):
    """Add a link from a library record to a canonical AC record. A link
    that exists is updated to this status and note; a decided link is kept
    by later imports. A confirmed link is the maintainer's decision."""
    if item.status != "candidate":
        require_maintainer(request)
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM library_records WHERE external_key = %s", (item.record,))
            record = cur.fetchone()
            if record is None:
                raise HTTPException(status_code=404, detail="no such library record")
            cur.execute(_LINK_TARGETS[item.target_type], (item.target,))
            target = cur.fetchone()
            if target is None:
                raise HTTPException(status_code=404,
                                    detail=f"no {item.target_type} named {item.target!r}")
            cur.execute(
                """
                INSERT INTO library_links (record_id, target_type, target_id, basis, status,
                                           note, decided_by, decided_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (record_id, target_type, target_id) DO UPDATE
                    SET status = EXCLUDED.status, note = EXCLUDED.note,
                        decided_by = EXCLUDED.decided_by, decided_at = NOW()
                RETURNING id, status
                """,
                (record["id"], item.target_type, target["id"], item.basis, item.status,
                 item.note, item.decided_by))
            row = cur.fetchone()
        conn.commit()
    return row


@app.post("/library/links/{link_id}/decision", dependencies=MAINTAINER)
def library_link_decision(link_id: int, item: LibraryDecision):
    """Confirm or reject a proposed link to a canonical AC record."""
    if item.status not in ("confirmed", "rejected", "candidate"):
        raise HTTPException(status_code=422, detail="confirmed, rejected or candidate")
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE library_links SET status = %s, note = %s, decided_by = %s, "
                        "decided_at = NOW() WHERE id = %s RETURNING id, status",
                        (item.status, item.note, item.decided_by, link_id))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="no such link")
            return row


@app.post("/library/tasks/{task_id}", dependencies=MAINTAINER)
def library_task_status(task_id: int, item: LibraryDecision):
    """Close, dismiss or reopen a research task; a closed task is not
    reopened by a later import."""
    if item.status not in ("open", "done", "dismissed"):
        raise HTTPException(status_code=422, detail="open, done or dismissed")
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE library_tasks SET status = %s, note = %s, resolved_at = "
                        "CASE WHEN %s = 'open' THEN NULL ELSE NOW() END WHERE id = %s "
                        "RETURNING id, key, status",
                        (item.status, f"{item.decided_by}: {item.note}".strip(), item.status,
                         task_id))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="no such task")
            # A closed task's queued research job is not run.
            if row["status"] != "open":
                cur.execute(
                    "UPDATE jobs SET status = 'failed', error = %s, completed_at = NOW(), "
                    "lease_until = NULL WHERE unit_key = %s AND status = 'queued'",
                    (f"task {row['status']}", f"{library.RESEARCH}:{row['key']}"))
            return {"id": row["id"], "status": row["status"]}


class VerificationRequest(BaseModel):
    finding_ids: list[int] = Field(min_length=1, max_length=500)
    note: str = Field(default="", max_length=1000)


@app.post("/findings/verification-requests", dependencies=MAINTAINER)
def request_verification(item: VerificationRequest):
    """Queue finding-level verification (maintainer 2026-12-27): the findings,
    grouped by the record they are about, research.VERIFY_BATCH to a
    literature job that reads the source each rests on. A finding with no
    record, superseded, or already waiting for verification is skipped."""
    with db() as conn:
        with conn.cursor() as cur:
            out = _queue_verifications(cur, item.finding_ids, item.note)
        conn.commit()
    return out


def _queue_verifications(cur, finding_ids: list[int], note: str,
                         priority: float = research.VERIFY_PRIORITY) -> dict:
    cur.execute("SELECT id, finding, job_id, status, subject_capability_id AS cap, "
                "subject_implementation_id AS impl FROM findings WHERE id = ANY(%s) "
                "ORDER BY id", (finding_ids,))
    rows = cur.fetchall()
    cur.execute("SELECT (v->>'id')::bigint AS id FROM jobs, jsonb_array_elements("
                "CASE WHEN jsonb_typeof(input->'verify') = 'array' THEN input->'verify' "
                "ELSE '[]'::jsonb END) v WHERE job_type = %s AND status IN ('queued', 'running')",
                (research.LITERATURE,))
    waiting = {r["id"] for r in cur.fetchall()}
    found = {r["id"] for r in rows}
    skipped = [{"finding_id": i, "why": "not found"}
               for i in dict.fromkeys(finding_ids) if i not in found]
    groups: dict[tuple, list] = {}
    for r in rows:
        why = ("superseded" if r["status"] == "superseded" else "already queued"
               if r["id"] in waiting else "no record" if not (r["cap"] or r["impl"]) else None)
        if why:
            skipped.append({"finding_id": r["id"], "why": why})
        else:
            groups.setdefault((None if r["impl"] else r["cap"], r["impl"]), []).append(r)
    sources = knowledge._finding_sources(
        cur, sorted({r["job_id"] for r in rows if r["job_id"]}), per_job=8)
    jobs = []
    for (cap, impl), fs in groups.items():
        subject = _subject_brief(cur, cap, impl) or {}
        for i in range(0, len(fs), research.VERIFY_BATCH):
            part = fs[i:i + research.VERIFY_BATCH]
            ids = [f["id"] for f in part]
            text = research.VERIFY_QUESTION.format(
                n=len(part), name=subject.get("name") or subject.get("code") or "its record",
                ids=", ".join(map(str, ids)))
            cur.execute("INSERT INTO questions (question, status, priority, subject_capability_id, "
                        "subject_implementation_id) VALUES (%s, 'open', %s, %s, %s) RETURNING id",
                        (text, priority, cap, impl))
            qid = cur.fetchone()["id"]
            payload = research.verification_input(
                {"id": qid, "question": text, "subject": subject or None},
                [{"id": f["id"], "finding": f["finding"],
                  "sources_read": sources.get(f["job_id"], [])} for f in part])
            payload["maintainer_focus"] = {"focus": SOURCE_CHECK, "note": note, "pick": False}
            # Keyed as the question's research, so stage 4 (_collect_literature) adds none.
            queued = _enqueue(cur, unit_key=f"{research.LITERATURE}:question:{qid}",
                              job_type=research.LITERATURE, priority=priority,
                              payload=payload, question_id=qid)
            jobs.append({"job": (queued or {}).get("id"), "question": qid,
                         "subject": subject.get("code"), "findings": ids})
    return {"jobs": jobs, "skipped": skipped}


#: A pack's material findings are verified (maintainer 2026-12-27): each time a
#: stage is queued, every finding of its brief that states a hazard or a quantity
#: and has no verification yet, hazards first. This many go at
#: research.VERIFY_PRIORITY; the rest are queued behind them at
#: research.VERIFY_OVERFLOW_PRIORITY, so none is dropped (independent audit
#: 2026-12-28). One already waiting is not queued again; one whose verification
#: job failed or was cancelled has none, so the next stage queues it again.
MATERIAL_VERIFY = 24
_MATERIAL_HAZARD = re.compile(r"hazard|injur|fatal|burn|scald|shock|electrocut|fire|explos|toxic|poison|"
                              r"carcino|crush|pinch|entangl|kickback|amputat|collapse|overload|tipping|"
                              r"must not|unsafe", re.I)


def _material_findings(brief: dict) -> list[int]:
    """The brief's unverified findings that state a hazard, then those that state
    a quantity: in the graph's knowledge blocks and the project's research."""
    found = [f for block in ("design_knowledge", "technology_knowledge", "capability_knowledge")
             for f in ((brief or {}).get(block) or {}).get("findings") or []]
    found += [f for q in (brief or {}).get("research") or [] if isinstance(q, dict)
              for f in q.get("findings") or []]
    hazards, quantities = [], []
    for f in found:
        if not (isinstance(f, dict) and str(f.get("id", "")).isdigit() and not f.get("verification")
                and f.get("status") != "disputed"):
            continue
        text = str(f.get("finding") or "")
        if _MATERIAL_HAZARD.search(text):
            hazards.append(int(f["id"]))
        elif f.get("quantitative") if "quantitative" in f else knowledge.quantitative(text):
            quantities.append(int(f["id"]))
    return list(dict.fromkeys(hazards + quantities))


@app.post("/graph/{kind}/{item_id}/decision", dependencies=MAINTAINER)
def graph_decision(kind: str, item_id: int, item: graph.GraphDecision):
    """The maintainer approves, rejects or reopens a need, capability or
    implementation (kind needs, capabilities or implementations), or
    rejects or restores a link, dependency or technology relation (kind links,
    dependencies or relations)."""
    with db() as conn:
        with conn.cursor() as cur:
            status, body = graph.decide(cur, kind, item_id, item)
        if status == 200:
            conn.commit()
    if status != 200:
        raise HTTPException(status_code=status, detail=body["detail"])
    return body


# ---------------------------------------------------------------------------
# Job claiming
# ---------------------------------------------------------------------------

#: A waiting job gains priority with age, so lower-priority work (need
#: progress, discovery, literature) is not starved by a steady flow of
#: higher-priority jobs (maintainer decision 2026-10-19): gently at first,
#: so small differences in age do not reorder the queue, then, past
#: STARVE_AFTER_DAYS, steeply enough that within about a week any eligible
#: job overtakes fresh focused work (maintainer 2026-12-27: no eligible job
#: waits indefinitely).
#: Job types of which only one runs at a time: a standard verification can
#: hold a long context for hours, and six at once filled the Spark's KV
#: cache and stopped all other work (2026-12-12).
SINGLE_FLIGHT = (modular.VERIFY,)
#: Source checks (literature jobs queued by _queue_verifications) running at a
#: time: five to eight at once took half the Spark (maintainer 2026-12-29).
SOURCE_CHECK = "finding verification"
SOURCE_CHECKS_MAX = 2
AGING_PER_DAY = 0.01
AGING_MAX = 0.15
STARVE_AFTER_DAYS = 3
STARVE_PER_DAY = 0.3
STARVE_MAX = 2.0
#: Jobs are claimed in tiers, highest first; within a tier by priority,
#: focus, aging and starvation, as before.
#: - RESERVED: RESERVED_MAX worker positions are kept for reviews of the
#:   knowledge graph at REVIEW_PRIORITY or above, and for any job whose
#:   maintainer_focus is marked "reserved" (maintainer 2026-12-27: engineering
#:   priority must not starve them; four instead of one 2026-12-30, when none
#:   had run for hours behind packs and articles). While fewer run, the next
#:   one goes ahead of all other work; beyond that they wait in their own
#:   tier. The reservation ends by itself when none is left waiting.
#: - ENGINEERING: pack drafts and pack reviews (maintainer 2026-12-27: most
#:   of the Spark's AC work goes to producing designs).
#: - ARTICLE: a build-pack job in articles.FORMAT, ahead of ordinary research
#:   (maintainer 2026-12-28). Focus did not do it: nearly all queued research
#:   carries a maintainer_focus, so its bonus no longer tells articles apart,
#:   and starvation lifts old research above any fresh job.
#: - everything else.
ENGINEERING = (research.BUILD_PACK, packs.REVIEW)
TIER_RESERVED, TIER_ENGINEERING, TIER_ARTICLE, TIER_OTHER = 3, 2, 1, 0
RESERVED_MAX = 4
_RESERVED = ("COALESCE({0}.input->'maintainer_focus'->>'reserved' = 'true' "
             f"OR ({{0}}.job_type = '{graph.REVIEW}' AND {{0}}.priority >= {graph.REVIEW_PRIORITY}), FALSE)")


@app.post("/jobs/claim")
def claim_job(item: JobClaim):
    if not item.job_types:
        raise HTTPException(
            status_code=400,
            detail="job_types must contain at least one job type",
        )

    owners = job_type_owners()
    foreign = sorted(
        t for t in item.job_types
        if t in owners and owners[t] != item.worker
    )
    if foreign:
        raise HTTPException(
            status_code=403,
            detail=f"job types reserved for another worker: {foreign}",
        )

    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH candidate AS (
                    SELECT id
                    FROM jobs
                    WHERE job_type = ANY(%s)
                      AND (%s::bigint IS NULL OR id = %s::bigint)
                      AND NOT (job_type = ANY(%s) AND EXISTS (
                            SELECT 1 FROM jobs r WHERE r.job_type = jobs.job_type
                              AND r.status = 'running' AND r.lease_until >= NOW()))
                      AND NOT (COALESCE(input->'maintainer_focus'->>'focus', '') = %s AND (
                            SELECT count(*) FROM jobs r WHERE r.status = 'running'
                              AND r.lease_until >= NOW()
                              AND r.input->'maintainer_focus'->>'focus' = %s) >= %s)
                      AND (
                            (
                                status = 'queued'
                                AND (
                                    worker = 'unassigned'
                                    OR worker = %s
                                )
                                AND (
                                    NOT (job_type = ANY(%s))
                                    OR input ? 'maintainer_focus'
                                )
                            )
                            OR
                            (
                                status = 'running'
                                AND lease_until < NOW()
                            )
                          )
                    ORDER BY
                        CASE WHEN """ + _RESERVED.format("jobs") + """
                                  AND (SELECT count(*) FROM jobs r WHERE r.status = 'running'
                                        AND r.lease_until >= NOW()
                                        AND """ + _RESERVED.format("r") + """) < %s
                             THEN %s
                             WHEN job_type = ANY(%s) AND COALESCE(input->>'format', '') <> %s THEN %s
                             WHEN job_type = %s AND input->>'format' = %s THEN %s
                             ELSE %s END DESC,
                        priority + LEAST(
                            EXTRACT(EPOCH FROM NOW() - created_at) / 86400 * %s, %s
                        ) + LEAST(GREATEST(
                            EXTRACT(EPOCH FROM NOW() - created_at) / 86400 - %s, 0) * %s, %s)
                        + CASE WHEN input ? 'maintainer_focus'
                                   OR project_id IN (SELECT id FROM projects WHERE priority)
                                 THEN 1 ELSE 0 END
                        - CASE WHEN project_id IN (
                                       SELECT p.id FROM projects p WHERE p.form = 'software'
                                       UNION
                                       SELECT p.id FROM projects p
                                       JOIN need_categories c ON c.name = ANY(%s)
                                       WHERE p.form IS NULL AND (c.id = p.category_id
                                         OR EXISTS (SELECT 1 FROM project_categories pc
                                                    WHERE pc.project_id = p.id
                                                    AND pc.category_id = c.id
                                                    AND pc.reason = %s)))
                                   OR input->>'category_id' IN (
                                       SELECT id::text FROM need_categories
                                       WHERE name = ANY(%s))
                                 THEN %s ELSE 0 END DESC,
                        created_at ASC, id ASC
                    FOR UPDATE SKIP LOCKED
                    LIMIT 1
                )
                UPDATE jobs AS j
                SET
                    status = 'running',
                    worker = %s,
                    started_at = COALESCE(j.started_at, NOW()),
                    attempts = j.attempts + 1,
                    lease_until = NOW() + INTERVAL '15 minutes',
                    error = NULL
                FROM candidate
                WHERE j.id = candidate.id
                RETURNING j.*;
                """,
                (
                    item.job_types,
                    item.job_id,
                    item.job_id,
                    list(SINGLE_FLIGHT),
                    SOURCE_CHECK,
                    SOURCE_CHECK,
                    SOURCE_CHECKS_MAX,
                    item.worker,
                    sorted(_paused_job_types()),
                    RESERVED_MAX,
                    TIER_RESERVED,
                    list(ENGINEERING),
                    articles.FORMAT,
                    TIER_ENGINEERING,
                    research.BUILD_PACK,
                    articles.FORMAT,
                    TIER_ARTICLE,
                    TIER_OTHER,
                    AGING_PER_DAY,
                    AGING_MAX,
                    STARVE_AFTER_DAYS,
                    STARVE_PER_DAY,
                    STARVE_MAX,
                    list(research.SOFTWARE_CATEGORIES),
                    research.FORMER_PRIMARY,
                    list(research.SOFTWARE_CATEGORIES),
                    research.SOFTWARE_PENALTY,
                    item.worker,
                ),
            )

            result = cur.fetchone()
            if result is not None:
                result = _refresh_on_claim(cur, result)

        conn.commit()

    return {
        "job": result,
    }


# ---------------------------------------------------------------------------
# Job lease heartbeat
# ---------------------------------------------------------------------------

@app.post("/jobs/{job_id}/heartbeat")
def heartbeat_job(job_id: int, item: JobHeartbeat):
    """Renew the lease of a running job, owner-checked.

    Long-running executors (Apollo/Hermes) call this while a job runs so
    its lease does not lapse and let another worker re-claim it.
    """
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET lease_until = NOW() + INTERVAL '15 minutes'
                WHERE id = %s
                  AND status = 'running'
                  AND worker = %s
                RETURNING id, status, worker, attempts, lease_until;
                """,
                (
                    job_id,
                    item.worker,
                ),
            )

            result = cur.fetchone()

        conn.commit()

    if result is None:
        raise HTTPException(
            status_code=409,
            detail="Job is not running or is not owned by this worker",
        )

    return {
        "job": result,
    }


# ---------------------------------------------------------------------------
# Job completion
# ---------------------------------------------------------------------------

@app.post("/jobs/{job_id}/complete")
def complete_job(job_id: int, item: JobComplete):
    # Structured results carried in the output are validated here, before
    # any write, and stored in the same transaction as the completion, so
    # a completed job and its results commit together. Pipeline job types
    # carry their own result contract (see research.py).
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT job_type, input FROM jobs WHERE id = %s", (job_id,))
            row = cur.fetchone()
            domain = bool(row) and (row["input"] or {}).get("track") == research.DOMAIN
            need_layers = _need_layers(cur) if domain else {}
    job_type = row["job_type"] if row else None
    section = (row["input"] or {}).get("section") if row else None
    try:
        findings = [
            FindingIn(**f) for f in item.output.get("findings") or []
        ]
        evidence = [
            EvidenceIn(**e) for e in item.output.get("evidence") or []
        ]
        discovery = (research.DiscoveryResult(**item.output)
                     if job_type == research.DISCOVERY else None)
        if job_type == research.REVIEW and isinstance(item.output.get("review"), dict):
            review_out = item.output["review"]
            for key, inner in (("review_knowledge", "knowledge"),
                               ("question_status", "question_status")):
                if key in item.output and inner not in review_out:
                    review_out[inner] = item.output[key]
        assessment = (research.AssessmentResult(**item.output).assessment
                      if job_type == research.ASSESSMENT else None)
        brief = (research.NeedBriefResult(**item.output).brief
                 if job_type == research.NEED_BRIEF else None)
        review = (research.ReviewResult(**item.output).review
                  if job_type == research.REVIEW else None)
        # A build-pack job in the Rev 2 format drafts one stage's files; the
        # old section-per-project build pack stores into build_packs.
        drafting = job_type == research.BUILD_PACK and packs.is_draft(row["input"])
        # An article job (the article pilot) writes one articles/<code>.md, checked here.
        writing = job_type == research.BUILD_PACK and articles.is_article(row["input"])
        build = (research.validate_build(section, item.output)
                 if job_type == research.BUILD_PACK and not drafting and not writing else None)
        draft = packs.validate_draft(row["input"], item.output) if drafting else None
        if writing:
            draft = articles.validate_article(row["input"], item.output)
        stage2 = (modular.validate(job_type, item.output)
                  if job_type in modular.JOB_TYPES else None)
        relations = (research.RelationsResult(**item.output)
                     if job_type == research.RELATIONS else None)
        progress = (research.ProgressResult(**item.output)
                    if job_type == research.PROGRESS else None)
        safety = (research.SafetyResult(**item.output)
                  if job_type == research.SAFETY else None)
        audited = (audit.AuditResult(**item.output)
                   if job_type == audit.AUDIT else None)
        graph_review = (graph.GraphReviewResult(**item.output)
                        if job_type == graph.REVIEW else None)
        library_research = (library.ResearchResult(**item.output)
                            if job_type == library.RESEARCH else None)
        pack_review = (packs.PackReviewResult(**item.output)
                       if job_type == packs.REVIEW else None)
        if assessment is not None:
            # Only a project filed under a technical domain lists the needs
            # it serves; an old category name counts as its successor.
            assessment.serves = list(dict.fromkeys(
                n for n in map(research.current_category, assessment.serves)
                if n in need_layers)) if domain else []
            if domain and not assessment.serves:
                raise ValueError("a technical-domain project's assessment must list the "
                                 "need categories it serves, by name")
    except (TypeError, ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=422,
            detail=f"invalid result for {job_type}: {exc}",
        ) from exc

    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET
                    status = 'completed',
                    output = %s,
                    completed_at = NOW(),
                    lease_until = NULL,
                    error = NULL
                WHERE id = %s
                  AND status = 'running'
                  AND worker = %s
                RETURNING *;
                """,
                (
                    Jsonb(draft if draft is not None else item.output),
                    job_id,
                    item.worker,
                ),
            )

            result = cur.fetchone()
            extra: dict = {}

            if result is not None:
                if findings and not _has_subject(cur, result["project_id"],
                                                 result["question_id"]):
                    # Research without a technical subject is not stored
                    # (migration 035); the job output keeps it.
                    extra["findings_without_subject"] = len(findings)
                    findings = []
                for f in findings:
                    cur.execute(
                        """
                        INSERT INTO findings (
                            project_id, question_id, finding, confidence, job_id
                        )
                        VALUES (%s, %s, %s, %s, %s);
                        """,
                        (
                            result["project_id"],
                            result["question_id"],
                            f.finding,
                            f.confidence,
                            job_id,
                        ),
                    )
                for e in evidence:
                    _store_evidence(cur, result["project_id"], e, job_id, item.worker)
                if job_type in research.KNOWING:
                    revised = _apply_revisions(cur, result, item.output.get("revisions"))
                    if revised:
                        extra["findings_revised"] = revised
                    verified = _apply_verifications(cur, result, item.output.get("verifications"),
                                                    {_norm_url(e.source_uri) for e in evidence},
                                                    item.worker)
                    if verified:
                        extra["findings_verification"] = verified
                if discovery is not None:
                    extra = {**extra, **_store_candidates(cur, result, discovery)}
                elif assessment is not None:
                    extra = {**extra, **_store_assessment(cur, result, assessment)}
                elif brief is not None:
                    cur.execute(
                        "INSERT INTO need_briefs (category_id, job_id, brief) "
                        "VALUES (%s, %s, %s)",
                        (result["input"]["category_id"], job_id,
                         Jsonb(brief.model_dump())),
                    )
                elif review is not None:
                    extra = {**extra, **_store_review(cur, result, review)}
                    triaged = _apply_question_status(cur, result, review.question_status)
                    if triaged:
                        extra["questions_triaged"] = triaged
                elif build is not None:
                    cur.execute(
                        "INSERT INTO build_packs (project_id, job_id, section, content) "
                        "VALUES (%s, %s, %s, %s)",
                        (result["project_id"], job_id, section, Jsonb(build)),
                    )
                elif stage2 is not None:
                    extra = _store_modular(cur, result, stage2)
                elif relations is not None:
                    extra = _store_relations(cur, result, relations)
                elif progress is not None:
                    extra = _store_progress(cur, result, progress,
                                            str(item.output.get("summary") or ""))
                elif safety is not None:
                    extra = _store_safety(cur, result, safety)
                elif audited is not None:
                    extra = _store_audit(cur, result, audited,
                                         str(item.output.get("summary") or ""))
                elif graph_review is not None:
                    extra = graph.store_review(cur, result, graph_review)
                    extra.update(_apply_correction(cur, result, graph_review.review, extra))
                elif pack_review is not None:
                    extra = packs.store_review(cur, result, pack_review)
                elif library_research is not None:
                    task_key = ((result["input"] or {}).get("task") or {}).get("key", "")
                    extra = {"library_research": library.store_research(
                        cur, task_key, library_research,
                        f"Applied Commons research worker (job {job_id})", job_id)}
                elif job_type == research.LITERATURE and result["question_id"]:
                    cur.execute(
                        "UPDATE questions SET status = 'answered' "
                        "WHERE id = %s AND status = 'open'",
                        (result["question_id"],),
                    )

        conn.commit()

    if result is None:
        raise HTTPException(
            status_code=409,
            detail="Job is not running or is not owned by this worker",
        )

    return {
        "job": result,
        "findings": len(findings),
        "evidence": len(evidence),
        **extra,
    }


_CODE_REPO = re.compile(r"^https?://(?:www\.)?(github\.com|gitlab\.com|codeberg\.org)/"
                        r"([^/#?]+)/([^/#?]+)", re.I)


def identity_keys(name: str, uris) -> set[str]:
    """What identifies a project across categories: its name without
    bracketed asides, punctuation or case, and each code-host repository
    it cites."""
    plain = re.sub(r"[^a-z0-9]+", "", re.sub(r"\(.*?\)", " ", str(name).lower()))
    keys = {f"name:{plain}"} if plain else set()
    for uri in uris or []:
        found = _CODE_REPO.match(str(uri))
        if found:
            host, owner, repo = (g.lower() for g in found.groups())
            keys.add(f"repo:{host}/{owner}/{repo.removesuffix('.git')}")
    return keys


def _known_identities(cur) -> dict[str, int]:
    """Identity key -> the project that now carries it (a merged duplicate
    resolves to its survivor)."""
    cur.execute("SELECT id, name, source_uris, merged_into FROM projects")
    rows = cur.fetchall()
    survivor = {r["id"]: r["merged_into"] for r in rows}

    def resolve(pid):
        for _ in range(10):
            if not survivor.get(pid):
                return pid
            pid = survivor[pid]
        return pid
    known: dict[str, int] = {}
    for r in sorted(rows, key=lambda r: r["id"]):
        for key in identity_keys(r["name"], r["source_uris"]):
            known.setdefault(key, resolve(r["id"]))
    return known


def _store_candidates(cur, job, discovery) -> dict:
    """New candidates from a discovery. A project already catalogued under
    another category (same name or repository) is listed under this one
    too instead of being added twice (section 4d)."""
    category_id = job["input"]["category_id"]
    cur.execute("SELECT layer, name FROM need_categories WHERE id = %s", (category_id,))
    category = cur.fetchone()
    known = _known_identities(cur)
    added = also = 0
    new = []
    for candidate in discovery.candidates:
        keys = identity_keys(candidate.name, candidate.source_uris)
        existing = next((known[k] for k in sorted(keys) if k in known), None)
        if existing is not None:
            cur.execute("SELECT category_id FROM projects WHERE id = %s", (existing,))
            if cur.fetchone()["category_id"] != category_id:
                _also_list(cur, existing, category_id,
                           f"found again by discovery job {job['id']} as {candidate.name}")
                also += 1
            continue
        cur.execute(
            """
            INSERT INTO projects (code, name, maslow_level, domain, status,
                                  category_id, summary, source_uris, discovered_by_job, form)
            VALUES (%s, %s, %s, %s, 'candidate', %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING
            RETURNING id;
            """,
            (f"c{category_id}-{research.slug(candidate.name)}", candidate.name,
             category["layer"], category["name"], category_id, candidate.summary,
             Jsonb(candidate.source_uris), job["id"], candidate.form),
        )
        row = cur.fetchone()
        if row is not None:
            added += 1
            new.append((row["id"], candidate))
            for key in keys:
                known.setdefault(key, row["id"])
    result = {"candidates": added, "also_listed": also}
    if job["input"].get("capability_id"):
        result.update(_discovered_designs(cur, job, new))
    return result


def _proposed_code(capability: str, name: str | None) -> str | None:
    """The code of a technology a discovery proposes for a capability."""
    if not name:
        return None
    return f"{capability.split('-')[0]}-{research.slug(name, 50).rstrip('-')}"


def _discovered_technologies(cur, job, capability, new) -> set:
    """For a capability with no technology (maintainer 2026-12-20): the
    technologies its discovered designs name become candidates, reviewed like
    any other (_rank_review). The codes of those created."""
    proposed: dict[str, dict] = {}
    for _, c in new:
        code = _proposed_code(capability["code"], c.new_technology)
        if code:
            proposed.setdefault(code, {
                "code": code, "capability": capability["code"], "kind": "technology",
                "name": c.new_technology, "description": c.new_technology_summary,
                "safety_critical": capability["safety_critical"]})
    cur.execute("SELECT code FROM implementations WHERE code = ANY(%s)", (list(proposed),))
    for r in cur.fetchall():
        proposed.pop(r["code"])
    if not proposed:
        return set()
    r = graph.apply_update(cur, graph.GraphUpdate(
        origin="applied-commons", proposed_by=f"candidate-discovery job {job['id']}",
        job_id=job["id"], summary=f"technologies found for capability {capability['code']}",
        implementations=list(proposed.values())))
    cur.execute("SELECT code FROM implementations WHERE code = ANY(%s) AND kind = 'technology' "
                "AND status <> 'rejected' AND update_id = %s", (list(proposed), r["update_id"]))
    return {x["code"] for x in cur.fetchall()}


def _discovered_designs(cur, job, new) -> dict:
    """A capability discovery's new projects become candidate designs under
    the technology each names, when it is one of the capability's own, or
    one it proposed for a capability with none (_discovered_technologies).
    Others are left unlinked for the maintainer: a missing relationship is
    better than a wrong one."""
    cur.execute("SELECT code, safety_critical FROM capabilities WHERE id = %s",
                (job["input"]["capability_id"],))
    capability = cur.fetchone()
    cap = capability["code"]
    techs = {t["code"] for t in _capability_technologies(cur, job["input"]["capability_id"])}
    proposed = set() if techs else _discovered_technologies(cur, job, capability, new)
    designs, unplaced = [], []
    for project_id, c in new:
        technology = (c.technology if c.technology in techs
                      else _proposed_code(cap, c.new_technology))
        if technology not in techs | proposed:
            unplaced.append(c.name)
            continue
        designs.append({"code": f"p{project_id}-{research.slug(c.name, 50)}", "capability": cap,
                        "technology": technology, "name": c.name[:200],
                        "description": research.clip_text(c.summary, 600),
                        "project_id": project_id})
    out: dict[str, Any] = {"designs": 0, "unplaced": unplaced}
    if proposed:
        out["technologies"] = sorted(proposed)
    if designs:
        r = graph.apply_update(cur, graph.GraphUpdate(
            origin="applied-commons", proposed_by=f"candidate-discovery job {job['id']}",
            job_id=job["id"], summary=f"designs found for capability {cap}",
            implementations=designs))
        out["designs"] = r["counts"].get("implementations_created", 0)
        out["design_update"] = r["update_id"]
    return out


def _store_assessment(cur, job, assessment) -> dict:
    project_id = job["project_id"]
    served = _served(cur, project_id)
    if served["graph"] and served["layer"] is not None:  # from its graph record
        layer = served["layer"]
    elif assessment.serves:  # a domain project: it takes the layer of what it serves
        layer = research.served_layer(assessment.serves, _need_layers(cur))
        cur.execute("UPDATE projects SET maslow_level = %s, serves = %s WHERE id = %s",
                    (layer, Jsonb(assessment.serves), project_id))
    else:
        layer = served["layer"]
    if layer is None:  # its graph record serves only technical domains: the stored layer
        cur.execute("SELECT maslow_level FROM projects WHERE id = %s", (project_id,))
        layer = (cur.fetchone() or {}).get("maslow_level")
    if layer is None:
        raise HTTPException(status_code=422, detail=(
            f"project {project_id} has no need layer: its capability serves no need "
            "and none is stored"))
    composite = research.composite_score(layer, assessment.scores)
    cur.execute(
        """
        INSERT INTO assessments (project_id, job_id, rubric_version, scores,
                                 composite, requirements, rationale)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (project_id, job["id"], research.RUBRIC_VERSION, Jsonb(assessment.scores),
         composite, Jsonb(assessment.requirements), assessment.rationale),
    )
    cur.execute("UPDATE projects SET score = %s, climates = %s WHERE id = %s",
                (composite, Jsonb(assessment.climates), project_id))
    questions = assessment.questions if _has_subject(cur, project_id) else []
    for text in questions:
        cur.execute(
            "INSERT INTO questions (project_id, question, priority) VALUES (%s, %s, %s)",
            (project_id, text, composite),
        )
    out = {"composite": composite, "questions": len(questions)}
    if len(questions) < len(assessment.questions):
        out["questions_without_subject"] = len(assessment.questions)
    return out


def _store_review(cur, job, review) -> dict:
    """Record a go/no-go review and act on the orchestrator's outcome
    (research.review_outcome) while the project is still active."""
    project_id = job["project_id"]
    number = int(job["input"]["review_number"])
    cur.execute("SELECT maslow_level, status FROM projects WHERE id = %s", (project_id,))
    project = cur.fetchone()
    layer = _served(cur, project_id)["layer"] or project["maslow_level"]
    outcome, composite, reason = research.review_outcome(layer, review, number)
    cur.execute(
        """
        INSERT INTO reviews (project_id, job_id, review_number, recommended,
                             outcome, scores, composite, fit, rationale, gaps)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (project_id, job["id"], number, review.decision, outcome,
         Jsonb(review.scores), composite, review.fit, review.rationale,
         Jsonb(review.gaps)),
    )
    if review.climates:  # the review's view supersedes the screening's
        cur.execute("UPDATE projects SET climates = %s WHERE id = %s",
                    (Jsonb(review.climates), project_id))
    if project["status"] != "active":
        return {"outcome": outcome, "composite": composite, "acted": False}
    cur.execute("UPDATE projects SET score = %s WHERE id = %s", (composite, project_id))
    _decide(cur, project_id, outcome, f"review {number}: {reason}; {review.rationale}",
            research.REVIEW_AUTHOR)
    if outcome == "park":
        cur.execute("UPDATE projects SET status = 'parked' WHERE id = %s", (project_id,))
    elif outcome == "continue":
        for text in (review.questions if _has_subject(cur, project_id) else []):
            cur.execute(
                "INSERT INTO questions (project_id, question, status, priority) "
                "VALUES (%s, %s, 'open', %s)",
                (project_id, text, composite),
            )
    return {"outcome": outcome, "composite": composite, "acted": True}


# ---------------------------------------------------------------------------
# Recovery of a failed job from a result its worker did return
# ---------------------------------------------------------------------------

RECOVERY_WORKER = "maintainer-recovery"


class JobRecover(BaseModel):
    output: dict[str, Any]
    recovered_by: str = Field(min_length=2, max_length=200)
    source: str = Field(default="", max_length=500)


@app.post("/jobs/{job_id}/recover", dependencies=MAINTAINER)
def recover_job(job_id: int, item: JobRecover):
    """Complete a job that failed for good from a result its worker did
    return, for example one refused by a limit that has since been relaxed.

    The result goes through the same validation and storage as
    ``/jobs/{id}/complete``. The job's worker becomes
    ``maintainer-recovery``, and its output records who recovered it, from
    where, and the error it had failed with. If the result is refused, the
    job stays failed exactly as it was.
    """
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT status, worker, error, completed_at FROM jobs "
                "WHERE id = %s FOR UPDATE", (job_id,))
            before = cur.fetchone()
            if before is None:
                raise HTTPException(status_code=404, detail="Job not found")
            if before["status"] != "failed":
                raise HTTPException(status_code=409,
                                    detail="only a failed job can be recovered")
            cur.execute(
                "UPDATE jobs SET status = 'running', worker = %s, "
                "lease_until = NOW() + INTERVAL '15 minutes' WHERE id = %s",
                (RECOVERY_WORKER, job_id))
        conn.commit()
    output = {**item.output, "recovered": {
        "by": item.recovered_by, "source": item.source,
        "failed_with": before["error"]}}
    try:
        return complete_job(job_id, JobComplete(worker=RECOVERY_WORKER, output=output))
    except Exception:
        with db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE jobs SET status = 'failed', worker = %s, error = %s, "
                    "completed_at = %s, lease_until = NULL "
                    "WHERE id = %s AND status = 'running' AND worker = %s",
                    (before["worker"], before["error"], before["completed_at"],
                     job_id, RECOVERY_WORKER))
            conn.commit()
        raise


# ---------------------------------------------------------------------------
# Job failure / retry
# ---------------------------------------------------------------------------

@app.post("/jobs/{job_id}/fail")
def fail_job(job_id: int, item: JobFail):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET
                    status = CASE
                        WHEN attempts < 3 THEN 'queued'
                        ELSE 'failed'
                    END,

                    worker = CASE
                        WHEN attempts < 3 THEN 'unassigned'
                        ELSE worker
                    END,

                    error = %s,
                    lease_until = NULL,

                    completed_at = CASE
                        WHEN attempts >= 3 THEN NOW()
                        ELSE NULL
                    END

                WHERE id = %s
                  AND status = 'running'
                  AND worker = %s

                RETURNING *;
                """,
                (
                    item.error,
                    job_id,
                    item.worker,
                ),
            )

            result = cur.fetchone()

        conn.commit()

    if result is None:
        raise HTTPException(
            status_code=409,
            detail="Job is not running or is not owned by this worker",
        )

    return {
        "job": result,
    }
