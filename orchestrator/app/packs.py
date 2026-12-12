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
