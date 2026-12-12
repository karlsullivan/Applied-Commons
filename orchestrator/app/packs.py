"""Independent review of engineering pack revisions (Rev 2, sections 8 and 10).

An engineering pack is a revision-controlled folder in the repository
(packs/<id>/<revision>/, with a manifest of file hashes). Its author may not
review it: the maintainer asks for an independent review, AC queues a
pack-review job carrying the pack's text files and its deterministic check
report, and a research worker reviews it. The review is stored against the
manifest hash it read, so a changed pack needs a new review. A review
recommends; it grants no maturity and releases nothing (that stays the
maintainer's decision, and safety-critical items need a competent person).
"""
import hashlib
import re
from typing import Any

from pydantic import BaseModel, Field, field_validator

from modular import _Clipped

REVIEW = "pack-review"
REVIEW_PRIORITY = 0.9
RECOMMENDATIONS = ("approve", "revise", "reject")
SEVERITIES = ("blocker", "major", "minor", "note")
AREAS = ("design-basis", "calculations", "drawings", "materials", "instructions", "safety",
         "commissioning", "operation", "economics", "sources", "completeness", "other")
MAX_FILES_CHARS = 160_000
PACK_ID = r"^AC-BP-[A-Z0-9][A-Z0-9-]{0,39}$"
REVISION = r"^[A-Z]{1,3}$"


def _choice(value: Any, options: tuple[str, ...], default: str) -> str:
    text = str(value or "").strip().lower().replace(" ", "-").replace("_", "-")
    return text if text in options else default


def _texts(value: Any, items: int, size: int) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)):
        return []
    return [str(v).strip()[:size] for v in value[:items] if str(v).strip()]


class ReviewRequest(BaseModel):
    """The maintainer's request: one pack revision, as the files it holds."""
    pack_id: str = Field(pattern=PACK_ID)
    revision: str = Field(pattern=REVISION)
    title: str = Field(min_length=3, max_length=200)
    manifest_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    commit: str = Field(default="", max_length=64)
    location: str = Field(default="", max_length=300)
    requested_by: str = Field(min_length=3, max_length=200)
    hazard: str = Field(default="low", pattern=r"^(low|moderate|high)$")
    files: dict[str, str]
    check_report: str = Field(default="", max_length=20_000)
    focus: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("files")
    @classmethod
    def _files(cls, files):
        if not files:
            raise ValueError("files must not be empty")
        for path in files:
            if not re.fullmatch(r"[A-Za-z0-9._/-]{1,200}", path) or ".." in path or path.startswith("/"):
                raise ValueError(f"bad file path {path!r}")
        total = sum(len(v) for v in files.values())
        if total > MAX_FILES_CHARS:
            raise ValueError(f"files hold {total} characters; the limit is {MAX_FILES_CHARS}")
        if "manifest.json" not in files:
            raise ValueError("files must include manifest.json")
        return dict(sorted(files.items()))

    @field_validator("focus", mode="before")
    @classmethod
    def _focus(cls, value):
        return _texts(value, 20, 400)


class PackFinding(_Clipped):
    area: str = "other"
    severity: str = "note"
    file: str = Field(default="", max_length=200)
    location: str = Field(default="", max_length=300)
    issue: str = Field(min_length=3, max_length=1500)
    suggestion: str = Field(default="", max_length=1500)
    source_url: str | None = Field(default=None, max_length=2000)

    @field_validator("area", mode="before")
    @classmethod
    def _area(cls, value):
        return _choice(value, AREAS, "other")

    @field_validator("severity", mode="before")
    @classmethod
    def _severity(cls, value):
        return _choice(value, SEVERITIES, "note")

    @field_validator("source_url", mode="before")
    @classmethod
    def _url(cls, value):
        text = str(value or "").strip()
        return text if re.match(r"^https?://", text) else None


class PackReview(_Clipped):
    recommendation: str
    summary: str = Field(min_length=10, max_length=3000)
    findings: list[PackFinding] = Field(default_factory=list, max_length=60)
    checked: list[str] = Field(default_factory=list)
    unchecked: list[str] = Field(default_factory=list)

    @field_validator("recommendation", mode="before")
    @classmethod
    def _recommendation(cls, value):
        text = str(value or "").strip().lower()
        if text not in RECOMMENDATIONS:
            raise ValueError(f"recommendation must be one of {list(RECOMMENDATIONS)}")
        return text

    @field_validator("checked", "unchecked", mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value, 30, 400)


class PackReviewResult(BaseModel):
    review: PackReview


def unit_key(req: ReviewRequest) -> str:
    return f"{REVIEW}:{req.pack_id}:{req.revision}:{req.manifest_sha256[:16]}"


def files_digest(files: dict[str, str]) -> str:
    h = hashlib.sha256()
    for path, text in sorted(files.items()):
        h.update(path.encode() + b"\0" + text.encode() + b"\0")
    return h.hexdigest()


def review_input(req: ReviewRequest) -> dict[str, Any]:
    """The job input for an independent review of one pack revision."""
    focus = "".join(f" Pay particular attention to: {f}." for f in req.focus)
    return {
        "pack_id": req.pack_id, "revision": req.revision, "title": req.title,
        "manifest_sha256": req.manifest_sha256, "commit": req.commit, "location": req.location,
        "requested_by": req.requested_by, "hazard": req.hazard,
        "files_sha256": files_digest(req.files),
        "instructions": (
            "Independently review this engineering pack revision before the maintainer "
            "decides on it (Applied Commons development instruction Rev 2, section 8). It "
            "was drafted by another run (requested_by names who asked): you are its "
            "independent check, so do not take its claims on trust. The pack's text files "
            "are in 'files' (path to content); its drawings are summarised in their "
            "metadata, and 'check_report' is the output of its deterministic checks. "
            "Judge whether a suitably skilled builder could build, commission and use "
            "this revision from these files without further design work, missing "
            "dimensions or guesswork, and whether it is safe within its stated limits. "
            "Check in particular: the duty and assumptions (design-basis.md); whether "
            "each calculation in engineering/calculations is correct, uses the right "
            "material values and relates to the drawn geometry (re-do the key "
            "arithmetic yourself); the joints and fastener patterns; that the BOM, cut "
            "list, stock plan and instructions agree; that the steps are in a buildable "
            "order with the right tools and tolerances; the hazards and their controls "
            "(risk-assessment.md, operating-guide.md); the acceptance tests; and that "
            "the status, cost and evidence claims are honest. Use web search to check "
            "material values, standards clauses and prices where you can, and cite "
            "the URL. Give one finding per issue: area (" + ", ".join(AREAS) + "), "
            "severity (blocker: must change before anyone builds it; major: must "
            "change before release; minor; note), file, location, issue, suggestion. "
            "recommendation: approve (no blocker or major issue), revise (say what in "
            "the summary) or reject (unsafe or unworkable). List what you checked and "
            "what you could not check. You grant no maturity and release nothing; an "
            "unknown stays unknown." + focus + " Never invent sources, measurements or "
            "test results."
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "review": {"recommendation": '
            '"approve|revise|reject", "summary": "", "findings": [{"area": "calculations", '
            '"severity": "blocker|major|minor|note", "file": "<path>", "location": '
            '"<section, check id or line>", "issue": "", "suggestion": "", "source_url": '
            '"<url or null>"}], "checked": [""], "unchecked": [""]}, "evidence": '
            '[{"source_uri": "<url>", "title": "", "source_type": ""}]}'
        ),
        "check_report": req.check_report,
        "files": req.files,
    }


def store_review(cur, job: dict, result: PackReviewResult) -> dict[str, Any]:
    """Record the review against the manifest hash it read."""
    payload = job["input"] or {}
    r = result.review
    reviewer = f"ac-research worker (pack-review job {job['id']})"
    cur.execute(
        "INSERT INTO pack_reviews (pack_id, revision, manifest_sha256, job_id, reviewer, "
        "recommendation, summary, findings, checked, unchecked) VALUES "
        "(%s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s::jsonb) RETURNING id",
        (payload.get("pack_id"), payload.get("revision"), payload.get("manifest_sha256"),
         job["id"], reviewer, r.recommendation, r.summary,
         _json([f.model_dump() for f in r.findings]), _json(r.checked), _json(r.unchecked)))
    review_id = cur.fetchone()["id"]
    counts: dict[str, int] = {}
    for f in r.findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    return {"pack_review": {"id": review_id, "recommendation": r.recommendation,
                            "findings": counts}}


def _json(value) -> str:
    import json
    return json.dumps(value)


# ---------------------------------------------------------------------------
# The pack registry (Rev 2, M2): need -> capability -> tool -> pack, and the
# release gate on granted maturity
# ---------------------------------------------------------------------------

MATURITY = ("identified", "researched", "selected", "engineered", "digitally verified",
            "prototyped", "validated", "reproduced")
VERIFIED = 4
PROTOTYPED = 5


class Registration(BaseModel):
    """One pack revision, registered from the repository: its manifest.json
    text exactly as committed, and the JSON output of its check.py."""
    manifest: str = Field(min_length=2, max_length=200_000)
    check_report: str = Field(min_length=2, max_length=60_000)
    commit: str = Field(default="", max_length=64)
    location: str = Field(default="", max_length=300)
    registered_by: str = Field(min_length=3, max_length=200)
    library_records: list[str] = Field(default_factory=list, max_length=50)


class MaturityGrant(BaseModel):
    """The maintainer's grant of package maturity to one registered revision."""
    level: int = Field(ge=0, le=7)
    granted_by: str = Field(min_length=3, max_length=200)
    approve_prototype: bool = False
    note: str = Field(default="", max_length=2000)
    evidence: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("evidence", mode="before")
    @classmethod
    def _evidence(cls, value):
        return _texts(value, 30, 500)


def parse_registration(reg: Registration) -> tuple[dict | None, str]:
    """The fields to store, or None and why not."""
    import json
    try:
        manifest = json.loads(reg.manifest)
        report = json.loads(reg.check_report)
    except ValueError as e:
        return None, f"manifest and check_report must be JSON ({e})"
    if not isinstance(manifest, dict) or not isinstance(report, dict):
        return None, "manifest and check_report must be JSON objects"
    pack_id, revision = str(manifest.get("id") or ""), str(manifest.get("revision") or "")
    if not re.fullmatch(PACK_ID, pack_id) or not re.fullmatch(REVISION, revision):
        return None, "manifest id must match AC-BP-<ID> and revision one to three capitals"
    title = str(manifest.get("title") or "").strip()
    if len(title) < 3:
        return None, "manifest has no title"
    results = report.get("results")
    if not isinstance(results, list) or "pass" not in report:
        return None, "check_report must be the output of check.py --json"
    passed = bool(report["pass"]) and all(bool(r.get("pass")) for r in results
                                          if isinstance(r, dict))
    links = manifest.get("graph") if isinstance(manifest.get("graph"), dict) else {}
    capabilities = links.get("capabilities") or []
    library = list(dict.fromkeys([*(links.get("library_records") or []), *reg.library_records]))
    status = manifest.get("status") if isinstance(manifest.get("status"), dict) else {}
    claimed = (status.get("package_maturity") or {}).get("claimed_by_author")
    return {
        "pack_id": pack_id, "revision": revision, "title": title[:200],
        "manifest_sha256": hashlib.sha256(reg.manifest.encode()).hexdigest(),
        "manifest": manifest, "check_passed": passed, "check_report": report,
        "need": links.get("need") or None,
        "capabilities": [str(c) for c in capabilities if c],
        "library_records": [str(k) for k in library if k],
        "maturity_claimed": claimed if isinstance(claimed, int) and 0 <= claimed <= 7 else None,
    }, ""


def register(cur, reg: Registration) -> tuple[int, dict]:
    """Store or refresh one pack revision and its links. A revision with
    granted maturity is frozen: a changed manifest needs a new revision."""
    from psycopg.types.json import Jsonb
    fields, why = parse_registration(reg)
    if fields is None:
        return 422, {"detail": why}
    need_id = None
    if fields["need"]:
        cur.execute("SELECT id FROM needs WHERE code = %s", (fields["need"],))
        row = cur.fetchone()
        if row is None:
            return 422, {"detail": f"no need {fields['need']!r}"}
        need_id = row["id"]
    cur.execute("SELECT id, code FROM capabilities WHERE code = ANY(%s)",
                (fields["capabilities"],))
    caps = {r["code"]: r["id"] for r in cur.fetchall()}
    missing = [c for c in fields["capabilities"] if c not in caps]
    if missing:
        return 422, {"detail": f"no capabilities {missing}"}
    cur.execute("SELECT id, external_key FROM library_records WHERE external_key = ANY(%s)",
                (fields["library_records"],))
    records = {r["external_key"]: r["id"] for r in cur.fetchall()}
    missing = [k for k in fields["library_records"] if k not in records]
    if missing:
        return 422, {"detail": f"no library records {missing}"}
    cur.execute("SELECT id, manifest_sha256, maturity_granted FROM pack_revisions "
                "WHERE pack_id = %s AND revision = %s", (fields["pack_id"], fields["revision"]))
    existing = cur.fetchone()
    if existing and existing["manifest_sha256"] != fields["manifest_sha256"] \
            and existing["maturity_granted"] is not None:
        return 409, {"detail": f"{fields['pack_id']} revision {fields['revision']} has granted "
                               "maturity; a changed manifest needs a new revision"}
    values = (fields["title"], fields["manifest_sha256"], Jsonb(fields["manifest"]),
              reg.commit, reg.location, need_id, fields["check_passed"],
              Jsonb(fields["check_report"]), fields["maturity_claimed"], reg.registered_by)
    if existing:
        cur.execute("UPDATE pack_revisions SET title = %s, manifest_sha256 = %s, manifest = %s, "
                    "commit_sha = %s, location = %s, need_id = %s, check_passed = %s, "
                    "check_report = %s, maturity_claimed = %s, registered_by = %s, "
                    "updated_at = NOW() WHERE id = %s RETURNING id", (*values, existing["id"]))
    else:
        cur.execute("INSERT INTO pack_revisions (title, manifest_sha256, manifest, commit_sha, "
                    "location, need_id, check_passed, check_report, maturity_claimed, "
                    "registered_by, pack_id, revision) VALUES "
                    "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
                    (*values, fields["pack_id"], fields["revision"]))
    rid = cur.fetchone()["id"]
    cur.execute("DELETE FROM pack_capabilities WHERE pack_revision_id = %s", (rid,))
    cur.execute("DELETE FROM pack_library_records WHERE pack_revision_id = %s", (rid,))
    for cap_id in caps.values():
        cur.execute("INSERT INTO pack_capabilities VALUES (%s, %s)", (rid, cap_id))
    for record_id in records.values():
        cur.execute("INSERT INTO pack_library_records VALUES (%s, %s)", (rid, record_id))
    return 200, {"registered": existing is None, "pack": revision_detail(cur, rid)}


def _latest_review(cur, pack_id: str, revision: str, manifest_sha256: str) -> dict | None:
    cur.execute("SELECT id, job_id, recommendation, summary, findings, created_at "
                "FROM pack_reviews WHERE pack_id = %s AND revision = %s "
                "AND manifest_sha256 = %s ORDER BY created_at DESC, id DESC LIMIT 1",
                (pack_id, revision, manifest_sha256))
    return cur.fetchone()


def grant(cur, pack_id: str, revision: str, item: MaturityGrant) -> tuple[int, dict]:
    """The release gate. Level 4 (digitally verified) or more needs a
    passing check report and an approving independent review of this
    manifest with no blocker or major finding; level 5 or more needs the
    evidence of the build; the author of the revision may not grant it."""
    cur.execute("SELECT * FROM pack_revisions WHERE pack_id = %s AND revision = %s",
                (pack_id, revision))
    row = cur.fetchone()
    if row is None:
        return 404, {"detail": "no such pack revision"}
    if item.granted_by.strip().lower() == row["registered_by"].strip().lower():
        return 409, {"detail": "the author of a revision may not grant its maturity"}
    review, refused = None, []
    if item.level >= VERIFIED or item.approve_prototype:
        if not row["check_passed"]:
            refused.append("the check report does not pass")
        review = _latest_review(cur, pack_id, revision, row["manifest_sha256"])
        if review is None:
            refused.append("no independent review of this manifest")
        else:
            if review["recommendation"] != "approve":
                refused.append(f"the latest review recommends {review['recommendation']}")
            open_ = [f for f in review["findings"] or []
                     if f.get("severity") in ("blocker", "major")]
            if open_:
                refused.append(f"the latest review has {len(open_)} blocker or major findings")
    if item.approve_prototype and item.level < VERIFIED:
        refused.append("a prototype build is approved only at level 4 or more")
    if item.level >= PROTOTYPED and not item.evidence:
        refused.append(f"level {item.level} ({MATURITY[item.level]}) needs evidence")
    if refused:
        return 409, {"detail": "; ".join(refused)}
    from psycopg.types.json import Jsonb
    cur.execute("UPDATE pack_revisions SET maturity_granted = %s, prototype_approved = %s, "
                "granted_by = %s, granted_at = NOW(), grant_review_id = %s, grant_note = %s, "
                "grant_evidence = %s, updated_at = NOW() WHERE id = %s",
                (item.level, item.approve_prototype or (row["prototype_approved"]
                                                       and item.level >= VERIFIED),
                 item.granted_by, review["id"] if review else None, item.note,
                 Jsonb(item.evidence), row["id"]))
    return 200, {"pack": revision_detail(cur, row["id"])}


_LIST = (
    "SELECT p.id, p.pack_id, p.revision, p.title, p.manifest_sha256, p.commit_sha, p.location, "
    "p.check_passed, p.maturity_claimed, p.maturity_granted, p.prototype_approved, "
    "p.granted_by, p.granted_at, p.grant_review_id, p.grant_note, p.grant_evidence, "
    "p.registered_by, p.created_at, p.updated_at, n.code AS need, "
    "(SELECT coalesce(jsonb_agg(c.code ORDER BY c.code), '[]'::jsonb) FROM pack_capabilities pc "
    " JOIN capabilities c ON c.id = pc.capability_id WHERE pc.pack_revision_id = p.id) "
    "AS capabilities, "
    "(SELECT coalesce(jsonb_agg(jsonb_build_object('key', r.external_key, 'name', r.name) "
    " ORDER BY r.external_key), '[]'::jsonb) FROM pack_library_records pl "
    " JOIN library_records r ON r.id = pl.record_id WHERE pl.pack_revision_id = p.id) "
    "AS library_records "
    "FROM pack_revisions p LEFT JOIN needs n ON n.id = p.need_id "
)


def _shape(cur, row: dict) -> dict:
    level = row["maturity_granted"]
    row["maturity"] = None if level is None else {"level": level, "name": MATURITY[level]}
    review = _latest_review(cur, row["pack_id"], row["revision"], row["manifest_sha256"])
    row["review"] = None if review is None else {
        k: review[k] for k in ("id", "job_id", "recommendation", "created_at")}
    return row


def revision_detail(cur, rid: int) -> dict:
    cur.execute(_LIST + "WHERE p.id = %s", (rid,))
    return _shape(cur, cur.fetchone())


def listing(cur, pack_id: str | None = None, capability_id: int | None = None,
            need_id: int | None = None, library_record: str | None = None) -> list[dict]:
    """Registered pack revisions, newest first, by pack, capability, need or
    library record."""
    cur.execute(
        _LIST + "WHERE (%s::text IS NULL OR p.pack_id = %s) "
        "AND (%s::bigint IS NULL OR EXISTS (SELECT 1 FROM pack_capabilities pc "
        "     WHERE pc.pack_revision_id = p.id AND pc.capability_id = %s)) "
        "AND (%s::bigint IS NULL OR p.need_id = %s) "
        "AND (%s::text IS NULL OR EXISTS (SELECT 1 FROM pack_library_records pl "
        "     JOIN library_records r ON r.id = pl.record_id "
        "     WHERE pl.pack_revision_id = p.id AND r.external_key = %s)) "
        "ORDER BY p.pack_id, p.revision DESC",
        (pack_id, pack_id, capability_id, capability_id, need_id, need_id,
         library_record, library_record))
    return [_shape(cur, r) for r in cur.fetchall()]
