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
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

import packmodel
import packdata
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
    #: The worker the job is queued for. 'unassigned' (the default) lets AC's
    #: worker take it; a named worker (the daily Mistral review window,
    #: 'mistral-review') is the only one that claims it until a failed attempt
    #: hands it back to AC's worker.
    worker: str = Field(default="unassigned", pattern=r"^[a-z][a-z0-9-]{2,40}$")
    #: An earlier review of this pack revision (pack_reviews.id) that this
    #: request supplements: only the points in ``focus`` are reviewed, with
    #: what follows from them (follow-up audit 2026-12-22).
    supplement_of: int | None = None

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
    #: Who reviewed, as the completing worker names itself (a model and how it
    #: was run); without it the review is AC's worker's.
    reviewer: str | None = Field(default=None, max_length=300)


def unit_key(req: ReviewRequest) -> str:
    """One review of a manifest; a supplement of an earlier review is its own
    unit, once for each set of points it is asked to check."""
    key = f"{REVIEW}:{req.pack_id}:{req.revision}:{req.manifest_sha256[:16]}"
    if req.supplement_of is not None:
        points = hashlib.sha256("\n".join(req.focus).encode()).hexdigest()[:8]
        key += f":supplement:{req.supplement_of}:{points}"
    return key


def files_digest(files: dict[str, str]) -> str:
    h = hashlib.sha256()
    for path, text in sorted(files.items()):
        h.update(path.encode() + b"\0" + text.encode() + b"\0")
    return h.hexdigest()


def review_input(req: ReviewRequest, earlier: dict | None = None) -> dict[str, Any]:
    """The job input for an independent review of one pack revision; with
    ``earlier`` (a stored review of it), for a supplemental review of the
    points the request names."""
    focus = "".join(f" Pay particular attention to: {f}." for f in req.focus)
    supplement = {} if earlier is None else {
        "supplement_of": earlier["id"],
        "earlier_review": {k: earlier[k] for k in ("id", "recommendation", "summary", "findings",
                                                   "unchecked")}}
    lead = "" if earlier is None else (
        f"This is a supplemental review. Review {earlier['id']} of this pack revision is in "
        "'earlier_review'. Check only the points named under 'Pay particular attention to' and "
        "what follows from them: whether each earlier finding they concern is closed, and "
        "whether the change has consequences elsewhere in the pack. Do not repeat the rest of "
        "the review; your recommendation is about those points. ")
    out = _review_input(req, focus, lead)
    out.update(supplement)
    return out


def _review_input(req: ReviewRequest, focus: str, lead: str) -> dict[str, Any]:
    return {
        "pack_id": req.pack_id, "revision": req.revision, "title": req.title,
        "manifest_sha256": req.manifest_sha256, "commit": req.commit, "location": req.location,
        "requested_by": req.requested_by, "hazard": req.hazard,
        "files_sha256": files_digest(req.files),
        "instructions": lead + (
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
            "the summary) or reject (unsafe or unworkable). Report briefly: a pack "
            "with no blocker or major issue needs a summary of a few sentences and no "
            "more. Leave 'checked' empty and list only what you could not check. You "
            "grant no maturity and release nothing; an unknown stays unknown." + focus + " Never invent sources, measurements or "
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
        "focus": list(req.focus),
        "files": req.files,
    }


def store_review(cur, job: dict, result: PackReviewResult) -> dict[str, Any]:
    """Record the review against the manifest hash it read."""
    payload = job["input"] or {}
    r = result.review
    reviewer = (f"{result.reviewer.strip()} (pack-review job {job['id']})" if (result.reviewer or "").strip()
                else f"ac-research worker (pack-review job {job['id']})")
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
# Drafting a pack revision in stages (Rev 2 format)
# ---------------------------------------------------------------------------

#: A build-pack job whose input carries this format drafts the files of one
#: stage of a pack revision. The maintainer reviews each stage against a
#: released pack and the pack checks, exports the accepted files into
#: packs/<id>/<revision>/ and sends findings back as a redraft. The old
#: section-per-project build pack (research.BUILD_SECTIONS) stays paused.
DRAFT_FORMAT = "ac-pack-draft/1"
DRAFT_PRIORITY = 0.95
#: The files each stage writes, in drafting order.
STAGES = {
    "basis": ("design-basis.md", "design/parameters.json", "sources/sources.md", "ATTRIBUTION.md"),
    "model": ("design/model.json",),
    "calculations": ("engineering/calculations/calc.py", "engineering/calculations/results.md",
                     "engineering/calculations/results.json", "engineering/risk-assessment.md"),
    "materials": ("materials/bom.csv", "materials/procurement.md", "materials/tools.csv",
                  "materials/cut-list.csv", "materials/stock-plan.csv"),
    "costs": ("materials/prices.csv", "materials/bom.csv", "economics/productive-economics.md"),
    "build": ("construction/instructions.md", "commissioning/acceptance-tests.md",
              "commissioning/test-record.csv"),
    "operation": ("operation/operating-guide.md", "operation/maintenance.md", "README.md"),
}
#: The model tool's own text: the worker of a model stage runs it on its draft.
_MODEL_TOOL = Path(packmodel.__file__).read_text(encoding="utf-8")
#: The stage checks (stagecheck.py): every stage's worker runs them on its files before returning.
_STAGE_TOOL = Path(__file__).with_name("stagecheck.py").read_text(encoding="utf-8").replace(
    "from packdata import HEADERS, TESTS, validate",
    Path(packdata.__file__).read_text(encoding="utf-8"))
MAX_DRAFT_INPUT_CHARS = 150_000
MAX_DRAFT_FILE_CHARS = 60_000
MAX_DRAFT_OUTPUT_CHARS = 180_000
REQUIREMENT_ROWS = ("Intended application", "Required performance", "Capacity and working envelope",
                    "Operating environment", "Duty cycle", "Accuracy and tolerances",
                    "Available materials and components", "Manufacturing constraints",
                    "Maintenance requirements", "Safety requirements", "Cost constraints",
                    "Acceptance criteria")
TEST_RECORD_HEADER = ",".join(packdata.HEADERS[packdata.TESTS])

_STAGE_TASKS = {
    "basis": (
        "design-basis.md: the scope (what this pack covers, and what it leaves to suppliers or "
        "other documents), the design selected and why, a '## Requirements' table with one row "
        "for each of: " + "; ".join(REQUIREMENT_ROWS) + " (each stated, or 'not applicable: "
        "<reason>'), the design parameters with units and sources, the assumptions, and the "
        "limits of use. design/parameters.json: one JSON object of the governing parameters, "
        "each {\"value\", \"unit\", \"source\"}. sources/sources.md: every source the pack relies "
        "on, with URL, licence and what it supports. ATTRIBUTION.md: the upstream design, its "
        "authors and licence, and what this pack adds or changes. The basis fixes what the design "
        "must do and what it is; it does not check strength, stiffness or stability (the calculations "
        "stage does that in code) but states the loads, limits and material values those checks will "
        "use. Before writing it, confirm from the dimensions that the configuration works: each part "
        "that moves, bears, clamps or must reach something is placed where it can, nothing blocks it, "
        "and every load has a path to the ground."),
    "model": (
        "design/model.json: the whole design placed in space as one parametric model, format "
        "ac-pack-model/1. 'tools' holds MODEL-GUIDE.md (the format, with a worked example: read it "
        "first) and model.py (the checker that will be run on your file). Put every physical part "
        "of the design, and every point its function depends on (pivots, contact points, fixings, "
        "what the user must reach), in one frame in millimetres, each number a value or an "
        "'=expression' of design/parameters.json (in 'earlier'), so that the drawing, the CAD "
        "model and the parts list are generated from this file and from nothing else. State a "
        "check for every geometric condition the design needs to work and for every overall "
        "dimension the design basis gives. Save design/parameters.json and your "
        "design/model.json in a folder, save model.py beside it and run 'python3 model.py "
        "<folder>' until it reports no ERROR, no FAIL and nothing FOUND: a failing check is "
        "fixed in the geometry, never deleted or loosened. If design/parameters.json or "
        "design-basis.md is wrong, or lacks a value the geometry needs, do not change them: put "
        "the value in the model's 'let' with a note, and say in 'gaps' what the basis must change."),
    "calculations": (
        "engineering/calculations/calc.py: a Python 3 standard-library script, run from the pack "
        "folder, that reads design/parameters.json and checks each performance requirement and "
        "failure mode the design basis names, citing the method and material values it uses. "
        "Run it and write its output into results.json (pack, revision, parameters_sha256_12: "
        "the first 12 hex digits of the SHA-256 of parameters.json's bytes, and checks: [{id, "
        "what, value, limit, unit, pass}]) and results.md (each check: method, inputs, source, "
        "margin, and the assumptions). Where 'earlier' holds design/model.json, take spans, "
        "heights and positions from it, not from prose. engineering/risk-assessment.md: the hazards of making, "
        "installing, using and maintaining it, each with severity, likelihood, controls and "
        "residual risk."),
    "materials": (
        "materials/bom.csv: every part and material, with quantity, unit, specification and "
        "standard, and the parameter or document it comes from. procurement.md: where and how "
        "to buy each item, lead times, the substitutes allowed and what must not be "
        "substituted. tools.csv: the tools and gauges each step needs. cut-list.csv and "
        "stock-plan.csv: parts cut from stock and the stock to buy (with no cut parts, a header "
        "only). Where 'earlier' holds design/parts.csv (generated from the "
        "model), take every cut part, its size and its quantity from it. Leave the BOM's price "
        "columns blank: the next stage fills them."),
    "costs": (
        "materials/prices.csv: a dated price for each line of materials/bom.csv (in 'earlier'), "
        "with a 'match' column for each (specified: the product priced meets the line's "
        "specification; substitute: it does not, and the price is indicative; unconfirmed: its "
        "grade or treatment is still to be confirmed), "
        "from a seller of that part wherever it is sold, with the seller, its source URL, the "
        "region and whether tax is included, in EUR as the template's columns (converted at a "
        "stated rate and date where the seller prices in another currency); a price you cannot "
        "find is blank, with the reason. materials/bom.csv: the same file with its price columns "
        "filled from prices.csv and nothing else changed. economics/productive-economics.md: the "
        "cost to build, run and maintain it, and what it delivers, from these prices."),
    "build": (
        "construction/instructions.md: the competencies needed; the build and installation in "
        "a buildable order, each step with its tools, dimensions and tolerances, its quality "
        "check (what to measure, the acceptable range, what to do outside it) and the hazards "
        "and controls from engineering/risk-assessment.md. commissioning/acceptance-tests.md: "
        "a table of tests with ids T1, T2, ... in its first column, each with its method, the "
        "predicted value or limit from results.md and its pass criterion. "
        "commissioning/test-record.csv: header " + TEST_RECORD_HEADER + ", one row per test "
        "with revision filled in and result blank: nobody has tested it."),
    "operation": (
        "operation/operating-guide.md: who may operate it, daily use, limits, hazards and "
        "controls, faults and what to do. operation/maintenance.md: the inspections and "
        "maintenance tasks with their intervals, parts and tools, and the end-of-life "
        "criteria. README.md: what the pack is and its status (a draft: not built, not "
        "reviewed, not released), its files in reading order, and its limits of use."),
}


class DraftRequest(BaseModel):
    """The maintainer's request: one stage of one pack revision. An Applied
    Commons design has no catalogue project: project_id is then left out."""
    project_id: int | None = None
    pack_id: str = Field(pattern=PACK_ID)
    revision: str = Field(pattern=r"^[A-Z]$")
    stage: str
    title: str = Field(min_length=3, max_length=200)
    requested_by: str = Field(min_length=3, max_length=200)
    hazard: str = Field(default="low", pattern=r"^(low|moderate|high)$")
    brief: dict[str, Any]
    template: dict[str, str]
    earlier: dict[str, str] = Field(default_factory=dict)
    previous: dict[str, str] = Field(default_factory=dict)
    findings: list[str] = Field(default_factory=list, max_length=60)
    focus: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("stage")
    @classmethod
    def _stage(cls, value):
        if value not in STAGES:
            raise ValueError(f"stage must be one of {list(STAGES)}")
        return value

    @field_validator("template", "earlier", "previous")
    @classmethod
    def _paths(cls, files):
        for path in files:
            _check_path(path)
        return dict(sorted(files.items()))

    @field_validator("findings", mode="before")
    @classmethod
    def _findings(cls, value):
        return _texts(value, 60, 1500)

    @field_validator("focus", mode="before")
    @classmethod
    def _focus(cls, value):
        return _texts(value, 20, 400)

    @model_validator(mode="after")
    def _size(self):
        if not self.template:
            raise ValueError("template must hold the released pack's files for this stage")
        total = (len(_json(self.brief)) + sum(len(v) for f in (self.template, self.earlier, self.previous)
                                              for v in f.values()))
        if total > MAX_DRAFT_INPUT_CHARS:
            raise ValueError(f"the request holds {total} characters; the limit is {MAX_DRAFT_INPUT_CHARS}")
        return self


def _check_path(path: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9._/-]{1,200}", path) or ".." in path or path.startswith("/"):
        raise ValueError(f"bad file path {path!r}")


def is_draft(payload: dict | None) -> bool:
    return (payload or {}).get("format") == DRAFT_FORMAT


def draft_key(req: DraftRequest) -> str:
    digest = hashlib.sha256(_json(req.model_dump(exclude={"requested_by"})).encode()).hexdigest()
    return f"build-pack:draft:{req.pack_id}:{req.revision}:{req.stage}:{digest[:16]}"


def draft_input(req: DraftRequest) -> dict[str, Any]:
    """The job input for drafting one stage of a pack revision."""
    files = list(STAGES[req.stage])
    own = f"{req.pack_id} revision {req.revision}"
    redraft = (" 'previous' is your earlier draft of these files and 'findings' the review of it: "
               "address every finding, and say how in 'summary'." if req.findings else "")
    focus = "".join(f" Pay particular attention to: {f}." for f in req.focus)
    return {
        "format": DRAFT_FORMAT, "pack_id": req.pack_id, "revision": req.revision,
        "stage": req.stage, "title": req.title, "hazard": req.hazard,
        "requested_by": req.requested_by, "files_allowed": files,
        "maintainer_focus": {"focus": f"pack draft {own}: {req.stage}", "note": "", "pick": False},
        "instructions": (
            f"Draft the '{req.stage}' stage of {own}, '{req.title}': an Applied Commons "
            "engineering pack (development instruction Rev 2), the documents from which a "
            "suitably skilled builder makes, installs, commissions, operates and maintains this "
            "design without further design work. Write only these files: " + ", ".join(files)
            + ". 'template' holds the same files from a released Applied Commons pack for a "
            "different design. CSV templates are replaced by the current headers. Follow the structure and level "
            "of detail, not their content. 'brief' holds what Applied Commons knows about this "
            "design (its record, the technology it realises, research findings, the safety "
            "review, earlier draft sections and the sources); read a primary document it names "
            "(web search and page extraction) where a value or a decision in these files rests on it, "
            "and only the part that does. 'earlier' holds this revision's files "
            "from stages already accepted: stay consistent with them (names, parameters, "
            "numbers) and do not rewrite them. " + _STAGE_TASKS[req.stage] + " "
            + packdata.instructions(files) + " Rules: state "
            f"'{own}' near the top of every Markdown file; give every number its source, the "
            "calculation in this pack it comes from, or mark it an assumption to check; work out "
            "every number you derive (areas, moments, stresses, deflections, quantities, totals, "
            "conversions) with python3 and copy the printed value, never by hand or in prose; never "
            "invent sources, measurements, prices, test results or approvals (a test not done "
            "is not done); copy only what a source's licence allows, and mark non-commercial "
            "material; name the competent person a safety-critical step needs. A file you "
            "cannot write properly from the sources, leave out and say why in 'gaps'."
            + redraft + focus + " Write each file to disk as soon as its content is settled, and work "
            "from your files rather than re-reading the brief. Before returning, save your files and "
            "the 'earlier' files in one folder at their paths, save stagecheck.py (in 'tools') beside it and "
            f"run 'python3 stagecheck.py <folder> {req.pack_id} {req.revision} {req.stage}' until it "
            "reports no FAIL: fix the files, never the check; what a NOTE line names goes in 'gaps'. "
            "Then build the result object with a short script (json.dump), so the file text is "
            "escaped correctly."),
        "output_format": (
            '{"summary": "<what you drafted, what you could not, and how each finding was '
            'addressed>", "files": {"<path>": "<the full file text>"}, "gaps": ["<file or '
            'topic: what is missing and why>"], "evidence": [{"source_uri": "<url>", "title": '
            '"", "source_type": ""}]}'),
        "brief": req.brief, "template": {**req.template, **packdata.templates(files)}, "earlier": req.earlier,
        "previous": req.previous, "findings": req.findings,
        "tools": {"stagecheck.py": _STAGE_TOOL,
                  **({"model.py": _MODEL_TOOL, "MODEL-GUIDE.md": packmodel.GUIDE} if req.stage == "model" else {})},
    }


class DraftResult(BaseModel):
    summary: str = Field(min_length=10, max_length=4000)
    files: dict[str, str]
    gaps: list[str] = Field(default_factory=list)

    @field_validator("gaps", mode="before")
    @classmethod
    def _gaps(cls, value):
        return _texts(value, 40, 800)


def validate_draft(payload: dict, output: dict) -> dict[str, Any]:
    """A draft's files, checked against its stage and cleaned (line ends, sizes,
    parseable JSON and CSV); the job output stores what this returns."""
    result = DraftResult(**output)
    allowed = STAGES.get(payload.get("stage"), ())
    files = {}
    for path, text in sorted(result.files.items()):
        _check_path(path)
        if path not in allowed:
            raise ValueError(f"{path} is not a file of the {payload.get('stage')!r} stage "
                             f"(allowed: {', '.join(allowed)})")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        if not text.strip():
            raise ValueError(f"{path} is empty")
        if len(text) > MAX_DRAFT_FILE_CHARS:
            raise ValueError(f"{path} holds {len(text)} characters; the limit is {MAX_DRAFT_FILE_CHARS}")
        if path.endswith(".json"):
            try:
                json.loads(text)
            except ValueError as exc:
                raise ValueError(f"{path} is not JSON: {exc}") from exc
        if path.endswith(".csv"):
            rows = list(csv.reader(io.StringIO(text)))
            if not rows or len(rows[0]) < 2:
                raise ValueError(f"{path} has no header row")
            if path == "commissioning/test-record.csv" and ",".join(rows[0]) != TEST_RECORD_HEADER:
                raise ValueError(f"{path} columns must be {TEST_RECORD_HEADER}")
        files[path] = text if text.endswith("\n") else text + "\n"
    if not files:
        raise ValueError("files must not be empty")
    issues = packdata.validate(files, stage=payload.get("stage"), earlier=payload.get("earlier"),
                               revision=payload.get("revision"))
    if issues:
        raise ValueError("; ".join(issues))
    extra = {}
    if "design/model.json" in files:
        # The model tool works the file out (arithmetic only: no drafted code runs). A model
        # it cannot draw is refused like any unreadable file; a failing check or a part that
        # touches nothing is kept with the result, for the export and the reviewer.
        model = json.loads(files["design/model.json"])
        if not isinstance(model, dict) or model.get("format") != packmodel.FORMAT:
            raise ValueError(f"design/model.json: format must be {packmodel.FORMAT!r}")
        parameters = (payload.get("earlier") or {}).get("design/parameters.json")
        if parameters:
            res = packmodel.resolve(json.loads(parameters), model)
            if res["errors"]:
                raise ValueError("design/model.json cannot be drawn: " + "; ".join(res["errors"][:6]))
            extra["model"] = packmodel.summary(res)
    total = sum(len(v) for v in files.values())
    if total > MAX_DRAFT_OUTPUT_CHARS:
        raise ValueError(f"files hold {total} characters; the limit is {MAX_DRAFT_OUTPUT_CHARS}")
    missing = [p for p in allowed if p not in files]
    return {**output, "summary": result.summary, "files": files, "gaps": result.gaps,
            "missing": missing, **extra}
