"""Applied Commons autonomous research pipeline: job specifications,
result validation, rubric scoring and admission.

Applied Commons owns what each job asks for and how results are judged;
the executor (Apollo and Hermes) only runs the instructions carried in each
job's input.
"""

from __future__ import annotations

import os
import re
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel, Field, field_validator, model_validator

RUBRIC_VERSION = "rubric-v1"
POLICY_REVISION = ("project-selection 2026-10-06 (rubric v1 admission, need briefs, "
                   "go/no-go review, build packs)")
DECISION_AUTHOR = "applied-commons orchestrator, rubric v1"
REVIEW_AUTHOR = "applied-commons orchestrator, review v1"
STEER_AUTHOR = "maintainer (steer)"
PRIORITY_AUTHOR = "maintainer (priority)"
MERGE_AUTHOR = "maintainer (merge)"

#: Pipeline job types (all executed by Apollo through Hermes).
NEED_BRIEF = "need-brief"
DISCOVERY = "candidate-discovery"
ASSESSMENT = "candidate-assessment"
LITERATURE = "literature-collection"
REVIEW = "project-review"
BUILD_PACK = "build-pack"
RELATIONS = "project-relations"

#: Relations between catalogue projects (policy section 4f): a new
#: project-relations job each month and each time RELATIONS_STEP more
#: projects have been assessed, once RELATIONS_MIN_ASSESSED have been.
RELATION_KINDS = ("uses", "enables", "alternative", "part-of")
RELATIONS_MIN_ASSESSED = 10
RELATIONS_STEP = 25
RELATIONS_PRIORITY = 0.7
RELATIONS_MAX_PROJECTS = 200

#: Progress towards done per need (policy section 4h): each brief
#: requirement at one of these levels, lowest first. A need-progress job
#: runs when what could meet a need changes, at most every
#: PROGRESS_MIN_DAYS days per need.
PROGRESS = "need-progress"
LEVELS = ("none", "candidate", "documented", "designed", "field-tested")
PROGRESS_PRIORITY = 0.6
PROGRESS_MIN_DAYS = 7
#: A need's status from its weakest requirement; "substantially solved"
#: is set only by the maintainer.
STATUS = {"none": "researching", "candidate": "candidates found",
          "documented": "documented", "designed": "designed",
          "field-tested": "field-tested"}
SOLVED = "substantially solved"

#: A category's need brief is refreshed after this many days.
BRIEF_REFRESH_DAYS = 90

#: Go/no-go review (policy section 4b). A project gets at most
#: MAX_REVIEWS reviews; a "continue" on the last one parks it.
MAX_REVIEWS = 3
BUILD_THRESHOLD = 0.60
BUILD_MIN_EVIDENCE = 0.4

#: Build pack sections, each one job (policy section 4c).
BUILD_SECTIONS = ("bom", "design", "assembly", "test")

#: Maintainer overrides (policy section 4d).
STEERS = ("build", "park")

#: Layers whose categories are scanned for candidates (policy section 1:
#: the development focus is the physiological and safety layers).
DISCOVERY_LAYERS = (1, 2)
DISCOVERY_PERIOD_DAYS = 14

#: Technical domains (taxonomy directive 2026-12-14, section 3): Energy;
#: Manufacturing and fabrication; Materials and resource processing;
#: Transport and logistics; Information, computing and communications;
#: Measurement, instrumentation and control. They classify knowledge and
#: never generate research: briefs, discovery, progress and module synthesis
#: run for need categories only. A project filed under a domain lists the
#: needs it serves and takes the most basic layer among them.
DOMAIN = "domain"
DOMAIN_ASSESSMENT_PRIORITY = 0.75
#: A category the directive retired keeps its row, id and history.
RETIRED = "retired"
#: The reason on a project's listing under its primary category from before
#: the migration (project_categories).
FORMER_PRIMARY = "primary category before the taxonomy migration of 2026-12-14"
#: Category names in use before the directive -> the category holding their
#: records now. None: reclassified record by record, or (continuity of
#: essential services) a cross-cutting requirement, not a need.
CATEGORY_RENAMES = {
    "Reproductive and early-life needs": "Physical and mental health",
    "Mobility and independent living": "Mobility and accessibility",
    "Continuity of essential services": None,
    "Environmental stability and resource security": "Environmental integrity",
    "Communication and relationships": "Communication and social connection",
    "Learning, competence and achievement": "Learning, knowledge and creativity",
    "Autonomy and productive capability": "Productive autonomy",
    "Fabrication and tools": "Manufacturing and fabrication",
    "Materials and circularity": "Materials and resource processing",
    "Communications and information": "Information, computing and communications",
    "Computing and open data": "Information, computing and communications",
    "Instrumentation and control": "Measurement, instrumentation and control",
    "Mapping and geospatial": None,
    "Cold chain and storage": None,
    "Environment and climate": "Environmental integrity",
    "Skills and know-how": "Learning, knowledge and creativity",
    "Finance and payments": None,
    # Needs consolidation 2026-12-22 (migration 037): the 18 needs became 13.
    "Shelter and thermal comfort": "Shelter, comfort and rest",
    "Sleep and rest": "Shelter, comfort and rest",
    "Mobility and independence": "Mobility and accessibility",
    "Healthy living environment": "Environmental integrity",
    "Relationships and communication": "Communication and social connection",
    "Community and participation": "Communication and social connection",
    "Autonomy and self-determination": "Productive autonomy",
    "Learning and competence": "Learning, knowledge and creativity",
    "Creativity and discovery": "Learning, knowledge and creativity",
    "Economic and livelihood security": None,
    "Meaning and purposeful contribution": None,
}


def current_category(name: str | None) -> str | None:
    """The category a name stands for now: an old name's successor (None
    when it has none), any other name unchanged."""
    key = (name or "").strip()
    return next((new for old, new in CATEGORY_RENAMES.items() if old.lower() == key.lower()),
                key)

#: What a catalogue project is (projects.form, migration 032): a physical
#: design, software, a knowledge source (documentation, data, a manual), a
#: generic method, an organisation, or a collection of other projects.
FORMS = ("hardware", "software", "knowledge", "method", "organisation", "collection")
#: Standalone software is the lowest priority (maintainer decision
#: 2026-12-10, AC Development Instruction Rev 2.0): jobs for a project of
#: form 'software' are claimed SOFTWARE_PENALTY behind other work of the
#: same priority, and such candidates are admitted SOFTWARE_PENALTY behind
#: other candidates. Software-last means writing code, not capturing
#: knowledge (2026-12-11), so form 'knowledge' is not put behind. A project
#: with no form yet falls back to the three all-software categories
#: (retired by the taxonomy migration, matched on its primary category or
#: its FORMER_PRIMARY listing). Recorded scores are unchanged, and a
#: maintainer priority still comes first.
SOFTWARE_CATEGORIES = ("Computing and open data", "Mapping and geospatial",
                       "Finance and payments")
SOFTWARE_PENALTY = 0.2


def project_form(value) -> str | None:
    """A form named by an agent, or None when it names none of FORMS."""
    value = str(value or "").strip().lower()
    return value if value in FORMS else None


def admission_attention(software: bool) -> float:
    """What is added to a candidate's composite when ordering admissions:
    standalone software goes behind; a technical domain gets no bump."""
    return -SOFTWARE_PENALTY if software else 0.0

#: Climate groups a project works in year-round (policy section 2b), broad
#: Koeppen groups. Cold-climate projects are a target in their own right
#: (maintainer decision 2026-10-07), and the proving ground's seasons
#: stand in for several groups.
CLIMATES = ("tropical", "arid", "temperate", "cold", "polar")
COLD_DISCOVERY_MIN = 2
_CLIMATE_GUIDE = (
    "Climates (where it works year-round, from evidence or sound "
    "engineering reasoning): tropical (hot and humid all year), arid "
    "(hot or cold deserts and drylands), temperate (mild winters), cold "
    "(long freezing winters and low winter sun, e.g. Canada, Scandinavia, "
    "Scotland, the northern US, Alaska), polar (tundra and ice)."
)

#: Rubric v1 weights (sum to 1). The evidence score is not weighted in;
#: it scales the composite (see composite_score).
WEIGHTS = {
    "need_layer": 0.20,
    "need_severity_reach": 0.20,
    "effectiveness": 0.15,
    "ease": 0.15,
    "cost": 0.15,
    "practicality": 0.15,
}
LAYER_SCORE = {1: 1.0, 2: 0.8, 3: 0.4, 4: 0.3, 5: 0.2}
ASSESSED_DIMENSIONS = (
    "need_severity_reach", "effectiveness", "ease", "cost", "practicality",
    "evidence",
)
REQUIREMENTS = (
    "need", "baseline", "improvement", "demonstration", "burden_removed",
    "practical_independence",
)

ADMIT_THRESHOLD = 0.55
ADMIT_MIN_EVIDENCE = 0.3
ADMIT_MIN_SOURCES = 2


def max_active_projects() -> int:
    return int(os.environ.get("MAX_ACTIVE_PROJECTS", "8"))


def composite_score(layer: int, scores: dict[str, float]) -> float:
    """Weighted rubric score scaled by evidence confidence.

    Weak evidence discounts a candidate (down to half) rather than
    zeroing it, so a promising but under-evidenced candidate stays on the
    shortlist without being admitted on unsupported claims.
    """
    values = {"need_layer": LAYER_SCORE[layer], **scores}
    weighted = sum(WEIGHTS[k] * values[k] for k in WEIGHTS)
    return round(weighted * (0.5 + 0.5 * scores["evidence"]), 4)


def slug(text: str, limit: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit] or "x"


# ---------------------------------------------------------------------------
# Result contracts (validated before anything is written)
# ---------------------------------------------------------------------------

_HTTP = r"^https?://"


class Candidate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    summary: str = Field(min_length=10, max_length=2000)
    source_uris: list[str] = Field(min_length=1, max_length=10)
    form: str | None = None
    #: A capability discovery's candidate: the code of the technology it
    #: realises, from the job's list; empty when none fits.
    technology: str | None = Field(default=None, max_length=120)
    #: When the capability has no technology yet (maintainer 2026-12-20): the
    #: technology the design realises, a method or machine class, and what it is.
    new_technology: str | None = None
    new_technology_summary: str = ""

    @field_validator("technology", mode="before")
    @classmethod
    def _technology(cls, value):
        value = str(value or "").strip().lower()
        return value or None

    @field_validator("new_technology", mode="before")
    @classmethod
    def _new_technology(cls, value):
        value = " ".join(str(value or "").split())[:120]
        return value if len(value) >= 3 else None

    @field_validator("new_technology_summary", mode="before")
    @classmethod
    def _new_technology_summary(cls, value):
        return clip_text(" ".join(str(value or "").split()), 600)

    @field_validator("form", mode="before")
    @classmethod
    def _form(cls, value):
        return project_form(value)

    @field_validator("source_uris")
    @classmethod
    def _http(cls, uris):
        for uri in uris:
            if not re.match(_HTTP, uri) or len(uri) > 2000:
                raise ValueError("source_uris must be http(s) URLs")
        return uris


class DiscoveryResult(BaseModel):
    candidates: list[Candidate] = Field(max_length=20)


class Assessment(BaseModel):
    scores: dict[str, float]
    requirements: dict[str, str]
    rationale: str = Field(min_length=20, max_length=4000)
    questions: list[str] = Field(default_factory=list, max_length=5)
    #: Technical-domain projects only: the need categories it serves (by name).
    serves: list[str] = Field(default_factory=list, max_length=14)
    climates: list[str] = Field(default_factory=list, max_length=5)

    @field_validator("climates")
    @classmethod
    def _climates(cls, items):
        return _check_climates(items)

    @field_validator("scores")
    @classmethod
    def _scores(cls, scores):
        if set(scores) != set(ASSESSED_DIMENSIONS):
            raise ValueError(f"scores must be exactly {list(ASSESSED_DIMENSIONS)}")
        for value in scores.values():
            if isinstance(value, bool) or not 0 <= value <= 1:
                raise ValueError("scores must be in 0..1")
        return scores

    @field_validator("requirements")
    @classmethod
    def _requirements(cls, reqs):
        if set(reqs) != set(REQUIREMENTS):
            raise ValueError(f"requirements must be exactly {list(REQUIREMENTS)}")
        for text in reqs.values():
            if len(text) > 3000:
                raise ValueError("requirement text too long")
        return reqs

    @field_validator("questions")
    @classmethod
    def _questions(cls, questions):
        for q in questions:
            if not 10 <= len(q) <= 500:
                raise ValueError("questions must be 10..500 characters")
        return questions


class AssessmentResult(BaseModel):
    assessment: Assessment


def _check_scores(scores: dict[str, float]) -> dict[str, float]:
    if set(scores) != set(ASSESSED_DIMENSIONS):
        raise ValueError(f"scores must be exactly {list(ASSESSED_DIMENSIONS)}")
    for value in scores.values():
        if isinstance(value, bool) or not 0 <= value <= 1:
            raise ValueError("scores must be in 0..1")
    return scores


def _check_climates(items: list[str]) -> list[str]:
    """Known climate groups only, lower-cased, in CLIMATES order."""
    given = {str(i).strip().lower() for i in items}
    return [c for c in CLIMATES if c in given]


def _check_texts(items: list[str], low: int, high: int) -> list[str]:
    for text in items:
        if not low <= len(text) <= high:
            raise ValueError(f"list entries must be {low}..{high} characters")
    return items


# Lenient limits (2026-11-22). Results were being rejected whole, after
# hours of research, because one descriptive field ran long (a time
# estimate over 300 characters, 16 repositories, 13 review gaps). For
# those fields an over-long value is now shortened rather than refused:
# text is cut at the limit and ends in an ellipsis, and a list keeps its
# first entries plus a note saying how many were left out.
ELLIPSIS = "…"


def clip_text(value: Any, limit: int) -> Any:
    """Cut a string to ``limit`` characters, ending in an ellipsis."""
    if isinstance(value, str) and len(value) > limit:
        return value[:limit - 1].rstrip() + ELLIPSIS
    return value


def clip_list(items: Any, limit: int, what: str) -> tuple[Any, str | None]:
    """Keep the first ``limit`` entries of a list. Returns the list and a
    note on what was left out (None when nothing was)."""
    if not isinstance(items, list) or len(items) <= limit:
        return items, None
    return items[:limit], (f"{len(items) - limit} further {what} listed by the "
                           f"researcher were left out (limit {limit})")


def clip_gaps(items: Any, limit: int, text_limit: int = 600) -> Any:
    """Gap lists: entries cut to ``text_limit`` characters; past ``limit``
    entries, the last one kept says how many more there were."""
    if not isinstance(items, list):
        return items
    items = [clip_text(i, text_limit) for i in items]
    if len(items) <= limit:
        return items
    return items[:limit - 1] + [f"... and {len(items) - limit + 1} more gaps "
                                f"listed by the researcher (limit {limit})"]


def _check_url(value: str | None, *, https_only: bool = False) -> str | None:
    if not value:
        return None
    pattern = r"^https://" if https_only else _HTTP
    if not re.match(pattern, value) or len(value) > 2000:
        raise ValueError("links must be https URLs" if https_only
                         else "links must be http(s) URLs")
    return value


class NeedBrief(BaseModel):
    users: str = Field(min_length=10, max_length=3000)
    severity: str = Field(min_length=10, max_length=3000)
    current_practice: str = Field(min_length=10, max_length=4000)
    requirements: list[str] = Field(min_length=1, max_length=10)
    constraints: list[str] = Field(default_factory=list, max_length=10)
    gaps: str = Field(default="", max_length=4000)

    @field_validator("requirements", "constraints")
    @classmethod
    def _items(cls, items):
        return _check_texts(items, 5, 600)


class NeedBriefResult(BaseModel):
    brief: NeedBrief


#: Lenient limits (see clip_text): longer values are shortened, not refused.
REVIEW_GAPS = 20
TIME_ESTIMATE_CHARS = 1000
DESIGN_REPOSITORIES = 30
DESIGN_FILES = 100
BUILD_GAPS = 20


class Review(BaseModel):
    decision: Literal["build", "continue", "park"]
    scores: dict[str, float]
    fit: str = Field(min_length=10, max_length=4000)
    rationale: str = Field(min_length=20, max_length=4000)
    gaps: list[str] = Field(default_factory=list, max_length=REVIEW_GAPS)
    questions: list[str] = Field(default_factory=list, max_length=3)
    climates: list[str] = Field(default_factory=list, max_length=5)
    #: What Applied Commons now knows about the project's technology:
    #: conclusions, recommended_design, alternatives, resolved, open.
    knowledge: dict[str, Any] = Field(default_factory=dict)
    #: The reviewer's triage of the project's questions, by id.
    question_status: list[dict[str, Any]] = Field(default_factory=list, max_length=200)

    @field_validator("climates")
    @classmethod
    def _climates(cls, items):
        return _check_climates(items)

    @field_validator("scores")
    @classmethod
    def _scores(cls, scores):
        return _check_scores(scores)

    @field_validator("knowledge", mode="before")
    @classmethod
    def _knowledge(cls, value):
        if not isinstance(value, dict):
            return {}
        out = {}
        for key in KNOWLEDGE_KEYS:
            item = value.get(key)
            if isinstance(item, str) and item.strip():
                out[key] = item.strip()[:3000]
            elif isinstance(item, list):
                out[key] = [str(v).strip()[:800] for v in item[:30] if str(v).strip()]
        return out

    @field_validator("gaps", mode="before")
    @classmethod
    def _clip_gaps(cls, items):
        return clip_gaps(items, REVIEW_GAPS)

    @field_validator("gaps")
    @classmethod
    def _gaps(cls, items):
        return _check_texts(items, 5, 600)

    @field_validator("questions")
    @classmethod
    def _questions(cls, items):
        return _check_texts(items, 10, 500)


class ReviewResult(BaseModel):
    review: Review


class BomItem(BaseModel):
    part: str = Field(min_length=1, max_length=300)
    quantity: float | str | None = None
    spec: str = Field(default="", max_length=1500)
    unit_cost: float | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=8)
    source_uri: str | None = None
    alternatives: str = Field(default="", max_length=1500)

    @field_validator("source_uri")
    @classmethod
    def _uri(cls, value):
        return _check_url(value)


class Bom(BaseModel):
    items: list[BomItem] = Field(min_length=1, max_length=200)
    total_cost: float | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=8)
    cost_basis: str = Field(default="", max_length=2000)


class Repository(BaseModel):
    url: str
    commit: str | None = Field(default=None, max_length=64)
    licence: str = Field(default="unknown", max_length=200)

    @field_validator("url")
    @classmethod
    def _url(cls, value):
        if not _check_url(value, https_only=True):
            raise ValueError("repository url is required")
        return value


DESIGN_KINDS = ("cad", "schematic", "pcb", "firmware", "drawing", "document",
                "data", "other")


class DesignFile(BaseModel):
    name: str = Field(min_length=1, max_length=300)
    kind: str = "other"
    uri: str
    format: str = Field(default="", max_length=40)
    licence: str = Field(default="unknown", max_length=200)

    @field_validator("kind")
    @classmethod
    def _kind(cls, value):
        return value if value in DESIGN_KINDS else "other"

    @field_validator("uri")
    @classmethod
    def _uri(cls, value):
        if not _check_url(value, https_only=True):
            raise ValueError("design file uri is required")
        return value


class Design(BaseModel):
    repositories: list[Repository] = Field(default_factory=list,
                                           max_length=DESIGN_REPOSITORIES)
    files: list[DesignFile] = Field(default_factory=list, max_length=DESIGN_FILES)


class Step(BaseModel):
    step: str = Field(min_length=1, max_length=300)
    detail: str = Field(default="", max_length=3000)
    safety: str = Field(default="", max_length=1000)


class Assembly(BaseModel):
    tools: list[str] = Field(default_factory=list, max_length=60)
    skills: list[str] = Field(default_factory=list, max_length=30)
    time_estimate: str = Field(default="", max_length=TIME_ESTIMATE_CHARS)
    steps: list[Step] = Field(min_length=1, max_length=150)

    @field_validator("time_estimate", mode="before")
    @classmethod
    def _clip_time(cls, value):
        return clip_text(value, TIME_ESTIMATE_CHARS)


class Criterion(BaseModel):
    criterion: str = Field(min_length=1, max_length=600)
    method: str = Field(default="", max_length=2000)
    target: str = Field(default="", max_length=600)


class FailureMode(BaseModel):
    mode: str = Field(min_length=1, max_length=600)
    effect: str = Field(default="", max_length=1000)
    mitigation: str = Field(default="", max_length=1000)


class Verification(BaseModel):
    acceptance: list[Criterion] = Field(min_length=1, max_length=40)
    safety: list[str] = Field(default_factory=list, max_length=40)
    failure_modes: list[FailureMode] = Field(default_factory=list, max_length=40)


SECTION_MODELS = {"bom": Bom, "design": Design, "assembly": Assembly,
                  "test": Verification}


def _max_length(field) -> int | None:
    for meta in field.metadata:
        limit = getattr(meta, "max_length", None)
        if isinstance(limit, int):
            return limit
    return None


def _text_type(annotation) -> bool:
    """str, or an optional str."""
    return annotation is str or (get_origin(annotation) in (Union, UnionType)
                                 and str in get_args(annotation))


def _submodel(annotation):
    """The model a field holds, directly or as list items."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    if get_origin(annotation) is list:
        args = get_args(annotation)
        if args and isinstance(args[0], type) and issubclass(args[0], BaseModel):
            return args[0]
    return None


def clip_to_model(model, data: Any) -> Any:
    """Shorten every over-long text field of ``data`` to ``model``'s limit
    (2026-12-01: a design section was refused after hours of research for
    three file names over 300 characters). Only text with a length limit is
    clipped; links have no length limit here and are never cut, and list
    lengths and every other check are left to the model."""
    if not isinstance(data, dict):
        return data
    out = dict(data)
    for name, field in model.model_fields.items():
        value = out.get(name)
        sub = _submodel(field.annotation)
        if isinstance(value, str) and _text_type(field.annotation):
            limit = _max_length(field)
            if limit:
                out[name] = clip_text(value, limit)
        elif sub is not None and isinstance(value, list):
            out[name] = [clip_to_model(sub, item) for item in value]
        elif sub is not None and isinstance(value, dict):
            out[name] = clip_to_model(sub, value)
    return out


def validate_build(section: str, output: dict) -> dict:
    """Validate one build pack section's result. Returns the content to
    store: the section body plus the gaps the worker reported (what the
    upstream project does not document)."""
    build = output.get("build")
    if not isinstance(build, dict):
        raise ValueError("a build pack result needs a 'build' object")
    build, notes = dict(build), []
    if section == "design":
        for key, limit in (("repositories", DESIGN_REPOSITORIES),
                           ("files", DESIGN_FILES)):
            build[key], note = clip_list(build.get(key, []), limit,
                                         "repositories" if key == "repositories"
                                         else "design files")
            if note:
                notes.append(note)
    build = clip_to_model(SECTION_MODELS[section], build)
    body = SECTION_MODELS[section](**build).model_dump()
    gaps = build.get("gaps") or []
    if not isinstance(gaps, list):
        raise ValueError("gaps must be a list")
    gaps = clip_gaps([str(g) for g in gaps], BUILD_GAPS - len(notes))
    body["gaps"] = _check_texts(gaps + notes, 1, 600)
    return body


# ---------------------------------------------------------------------------
# Instructions carried in each job's input
# ---------------------------------------------------------------------------

#: Libraries of practical and appropriate-technology documents a worker
#: should search where the topic fits, beyond general web search
#: (maintainer decision 2026-12-12). Most are free to read, not free to copy.
LIBRARIES = (
    "Where the topic fits, also search these libraries, which hold practical "
    "plans and manuals that general web search misses: USDA Farmers' Bulletins "
    "(US public domain; naldc.nal.usda.gov, archive.org); Canada Plan Service "
    "farm building plans (cold climate; the site is offline, use Internet "
    "Archive copies); NDSU Extension agricultural building plans (ndsu.edu); "
    "Practical Action technical briefs (practicalaction.org); the Appropriate "
    "Technology Library (villageearth.org); CD3WD (archive.org copies); New "
    "Alchemy Institute journals and bulletins (newalchemists.net); Project "
    "Gutenberg (gutenberg.org) and Project Runeberg (runeberg.org, Nordic) "
    "for old public-domain manuals; DIGAR, the National Library of Estonia's "
    "digital archive (digar.ee), for Estonian-language and Estonian-climate "
    "sources; the Whole Earth Catalog index (searchwhole.earth) for leads "
    "only, a few queries at most. Cite the exact document; check each "
    "document's own licence before reusing more than a short quote."
)

#: Every research job (controlling instruction 2026-12-15, sections 8 and 19).
_COMMON = (
    "Use web search and page extraction. Work only from sources you actually "
    "retrieved; cite their URLs. Never invent projects, sources, measurements "
    "or results. Be concise: prefer a few well-sourced results over many "
    "weak ones. Start from the existing knowledge in this input and do not "
    "repeat what it already settles. Finding that existing knowledge is "
    "enough, that an established technology already solves the problem, or "
    "that nothing useful and new turned up is a complete result: say which "
    "in the summary. Look at conventional, historical, commercial and "
    "public-domain technology as well as open-source projects; a developer's "
    "own claims are not independent evidence, and neither are Applied "
    "Commons pages or other AI-written text. " + LIBRARIES
)


def need_brief_input(category: dict) -> dict[str, Any]:
    return {
        "category": category["name"],
        "layer": category["layer"],
        "scope": category["scope"],
        "instructions": (
            f"Write a need brief for this human need, before any solution is "
            f"chosen: {category['name']} - {category['scope']} Establish, from "
            f"authoritative sources (UN agencies, WHO, World Bank, national "
            f"statistics, peer-reviewed studies, field organisations): who lacks "
            f"this need met and where (users, settings, numbers); how severe and "
            f"persistent the harm is; what people currently do about it and what "
            f"that costs (current_practice); the requirements a good open, "
            f"locally buildable solution must meet, measurable where possible "
            f"(for example 'removes 99.9% of E. coli', 'under US$50 in "
            f"materials'); practical constraints (power, tools, skills, "
            f"materials, climate, connectivity); and where existing solutions "
            f"fall short (gaps). The brief is used to judge candidate projects, "
            f"so make the requirements specific enough to test against. "
            f"{_COLD_BRIEF}{_COMMON}"
        ),
        "output_format": _BRIEF_FORMAT,
    }


_COLD_BRIEF = (
    "Cover cold-climate settings (long freezing winters and low winter "
    "sun: Canada, Scandinavia, Scotland, the northern US, Alaska) "
    "alongside low-income and tropical ones, and say where requirements "
    "differ there (freezing, heating, low winter sun). "
)

_BRIEF_FORMAT = (
    '{"summary": "<one paragraph>", "brief": {"users": "<who and where, '
    'with numbers>", "severity": "<how severe and persistent>", '
    '"current_practice": "<what people do now and its cost>", '
    '"requirements": ["<measurable requirement>"], "constraints": '
    '["<practical constraint>"], "gaps": "<where existing solutions '
    'fall short>"}, "evidence": [{"source_uri": "<url>", "title": "", '
    '"source_type": ""}]}'
)


def discovery_input(category: dict, known: list[str],
                    brief: dict | None = None) -> dict[str, Any]:
    against = ("Prefer candidates that can meet the need brief's requirements "
               "within its constraints. " if brief else "")
    what = "that address this human need: "
    return {
        "category": category["name"],
        "layer": category["layer"],
        "scope": category["scope"],
        **({"need_brief": brief} if brief else {}),
        "already_known": known[:100],
        "instructions": (
            f"Find up to 8 existing open-source projects (hardware or software, "
            f"with public designs or code) {what}"
            f"{category['name']} - {category['scope']} {against}Prefer mature, "
            f"documented, low-cost, locally buildable and maintainable work. "
            f"Where such projects exist, include at least {COLD_DISCOVERY_MIN} "
            f"that work year-round in cold climates (long freezing winters, "
            f"low winter sun: Canada, Scandinavia, Scotland, the northern US, "
            f"Alaska). Skip projects listed in already_known. {_COMMON}"
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "candidates": [{"name": "<project '
            'name>", "summary": "<what it is, who it helps, maturity>", '
            '"source_uris": ["<project or documentation URL>", ...], '
            '"form": "<hardware|software|knowledge>"}]}'
        ),
    }


# Research keyed to capabilities and technologies (maintainer architecture of
# 2026-12-17): discovery runs per capability gap, assessment judges a design
# against its capability and the criteria of the maps that use it. Need
# briefs are history.

def map_criteria(need: dict, per_level: int = 6) -> dict[str, Any]:
    """What one approved map asks of its capabilities, level by level: the
    outcome and the measurable criteria, clipped for a job input."""
    levels = {}
    for level, t in ((need.get("map") or {}).get("thresholds") or {}).items():
        if not isinstance(t, dict):
            continue
        rows = []
        for c in (t.get("criteria") or []) + (t.get("capacity") or []):
            if isinstance(c, dict) and c.get("metric"):
                target, unit = c.get("target"), c.get("unit") or ""
                if target is None:
                    row = f"{c['metric']} ({unit})" if unit else c["metric"]
                else:
                    row = " ".join(str(x) for x in (c["metric"], c.get("compare") or "",
                                                    target, unit) if x != "")
                rows.append(clip_text(row, 300))
        levels[level] = {"outcome": clip_text(t.get("outcome") or t.get("acceptance") or "", 600),
                         "criteria": rows[:per_level]}
    return {"need": need["code"], "name": need["name"], "levels": levels}


def capability_context(capability: dict, maps: list[dict],
                       technology: dict | None = None) -> dict[str, Any]:
    return {
        "code": capability["code"],
        "name": capability["name"],
        "purpose": clip_text(capability.get("purpose") or "", 600),
        "description": clip_text(capability.get("description") or "", 1500),
        "failure_modes": [clip_text(f, 300) for f in (capability.get("failure_modes") or [])[:20]],
        "maps": maps,
        **({"technology": {"code": technology["code"], "name": technology["name"]}}
           if technology else {}),
    }


def capability_discovery_input(capability: dict, maps: list[dict],
                               technologies: list[dict], known: list[str]) -> dict[str, Any]:
    return {
        "capability": capability_context(capability, maps),
        "technologies": technologies,
        "already_known": known[:100],
        "instructions": (
            "Applied Commons is short of proven designs for this capability: "
            f"{capability['name']}. Find up to 8 existing open designs (hardware, "
            "software or documented methods, with public designs, code or build "
            "instructions) that realise it. For each, give in technology the code "
            "of the technology it realises, from technologies; leave it empty if "
            "none fits. When technologies is empty, give in new_technology the name of "
            "the technology the design realises: a general method or machine class "
            "(for example 'Gravel road construction', not the design's own name), the "
            "same name for designs that realise the same technology; and in "
            "new_technology_summary one or two sentences on what it is. Prefer "
            "designs that can meet the maps' criteria and guard "
            "against the capability's failure modes; mature, documented, low-cost, "
            "locally buildable and maintainable work. Where such designs exist, "
            f"include at least {COLD_DISCOVERY_MIN} that work year-round in cold "
            "climates (long freezing winters, low winter sun: Canada, Scandinavia, "
            "Scotland, the northern US, Alaska). Skip designs listed in "
            f"already_known or under technologies. {_COMMON}"
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "candidates": [{"name": "<design '
            'name>", "summary": "<what it is, who it helps, maturity>", '
            '"source_uris": ["<design or documentation URL>", ...], '
            '"form": "<hardware|software|knowledge|method>", "technology": '
            '"<technology code, or empty>", "new_technology": "<when technologies is '
            'empty: the technology it realises>", "new_technology_summary": ""}]}'
        ),
    }


def assessment_input(project: dict) -> dict[str, Any]:
    capability = project.get("capability")
    brief = None if capability else project.get("brief")
    against = (
        "Judge it against the capability it realises and the criteria of the "
        "capability maps that use it: which criteria it meets, partly meets or "
        "misses, and which of the capability's failure modes it guards against. "
        "Score need_severity_reach as how much the capability matters to the "
        "needs on those maps and how many people they reach. "
        if capability else
        "Judge it against the need brief: which of its requirements the "
        "project meets, partly meets or misses, within its constraints. "
        if brief else ""
    )
    options = project.get("serves_options") or []
    # Only a project without a graph record is asked what a domain serves.
    domain = bool(options)
    serves = (
        "This project is filed under a technical domain: in serves, list the "
        "need categories (from serves_options, exact names) that it directly "
        "makes easier to meet, most important first; score need_severity_reach "
        "on those needs. "
        if domain else ""
    )
    output_format = (
        '{"summary": "<one paragraph>", "assessment": {"scores": '
        '{"need_severity_reach": 0.0, "effectiveness": 0.0, "ease": 0.0, '
        '"cost": 0.0, "practicality": 0.0, "evidence": 0.0}, '
        '"requirements": {"need": "", "baseline": "", "improvement": "", '
        '"demonstration": "", "burden_removed": "", '
        '"practical_independence": ""}, "rationale": "<why these scores>", '
        '"questions": ["<question>"], "climates": ["cold"]'
        + (', "serves": ["<need category>"]' if domain else "")
        + '}, "evidence": [{"source_uri": "<url>", "title": "", '
        '"source_type": ""}]}'
    )
    return {
        "project": project["name"],
        "serves": project.get("serves") or [],
        "layer": project["layer"],
        **({"track": DOMAIN, "serves_options": options} if domain else {}),
        "summary": project["summary"],
        "source_uris": project["source_uris"],
        **({"capability": capability} if capability else {}),
        **({"need_brief": brief} if brief else {}),
        "instructions": (
            f"Assess this open-source project for Applied Commons. {serves}{against}"
            "Score each "
            "dimension from 0 to 1 using the evidence you retrieve: "
            "need_severity_reach (how severe the need is and how many people "
            "or ecosystems it reaches), effectiveness (credible improvement "
            "over current practical alternatives), ease (ease of use and of "
            "implementation: build, deploy, operate), cost (1 = very low "
            "lifetime cost including materials, energy, maintenance and "
            "labour), practicality (parts, tools and skills realistically "
            "available locally; repairable; low connectivity needs), evidence "
            "(0 = no support, 0.5 = documented field use, 1 = independently "
            "reproduced results). Then state, briefly, each admission "
            "requirement: need, baseline, improvement, demonstration, "
            "burden_removed, practical_independence; write 'unknown' where "
            "the evidence does not say. Propose at most 3 engineering questions, "
            f"only where the answer would change whether or how the project is "
            f"used; none is a valid answer. List "
            f"climates. {_CLIMATE_GUIDE} {_COMMON}"
        ),
        "output_format": output_format,
    }


def served_layer(serves: list[str], layers: dict[str, int]) -> int | None:
    """A technical-domain project's layer: the most basic layer among the
    need categories it serves (``layers`` maps category name to layer)."""
    served = [layers[name] for name in serves if name in layers]
    return min(served) if served else None


#: Finding-level verification (maintainer 2026-12-27): a literature job shown
#: findings in 'verify' reads the source each rests on and records, finding by
#: finding, whether it supports it, where, and with what limits. An address
#: that responds is not support: support is a passage, quoted, at a location.
VERIFY_STATES = ("supported", "partly-supported", "not-supported", "contradicted",
                 "source-unavailable")
VERIFY_PRIORITY = 0.85
#: A pack's material findings past the first main.MATERIAL_VERIFY wait at this
#: priority: queued, so they are verified in turn (independent audit 2026-12-28).
VERIFY_OVERFLOW_PRIORITY = 0.6
VERIFY_BATCH = 8
VERIFY_QUESTION = "Verify {n} findings about {name} against the sources they rest on (findings {ids})"


def verification_input(question: dict, findings: list[dict]) -> dict[str, Any]:
    """A literature job that verifies known findings rather than adding new ones."""
    subject = question.get("subject")
    return {
        "question": question["question"],
        **({"subject": subject} if subject else {}),
        "verify": findings,
        "instructions": (
            "Verify the findings in 'verify', which Applied Commons already holds about the "
            "subject; do not research new ones. For each, find and read the primary source it "
            "rests on: the standard, regulation, agency publication, paper or manufacturer "
            "document it names, at that body's own site or a faithful copy, not a page that "
            "quotes or summarises it. 'sources_read' lists what the research that wrote it read. "
            "Return one entry in 'verifications' per finding, with status: supported (the "
            "source states it); partly-supported (it states part of it, or only under conditions "
            "the finding leaves out: say which in limitations); not-supported (the source does "
            "not state it); contradicted (the source states otherwise: give what it states in "
            "limitations); or source-unavailable (you could not read the source: say what you "
            "tried). For supported and partly-supported give source_url (the address you read, "
            "also listed in evidence), locator (section, clause, table or page) and excerpt (the "
            "passage, quoted, at most 500 characters); without all three the entry is not "
            "recorded. List any other source that disagrees in contradicting. Never mark a "
            "finding supported from a page that only quotes its source. Add a finding only to "
            "correct one. " + _COMMON
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "verifications": [{"finding_id": 0, "status": '
            '"supported|partly-supported|not-supported|contradicted|source-unavailable", '
            '"source_url": "<url>", "locator": "", "excerpt": "", "limitations": "", '
            '"contradicting": [{"source_url": "<url>", "locator": "", "note": ""}]}], '
            '"findings": [], "evidence": [{"source_uri": "<url>", "title": "", "source_type": ""}]}'
        ),
    }


def literature_input(question: dict) -> dict[str, Any]:
    """A question about a technical subject (closeout 2026-12-17), asked
    within a project or on its own."""
    subject = question.get("subject")
    return {
        "question": question["question"],
        **({"subject": subject} if subject else {}),
        **({"project": question["project_name"], "project_code": question["project_code"]}
           if question.get("project_code") else {}),
        "instructions": (
            "Collect and summarise the best available public evidence on this "
            "engineering question about its subject (the capability, technology, design "
            "or reference named in subject): designs, test results, field reports, costs. "
            "Record findings with honest confidence. "
            + _COMMON
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "findings": [{"finding": "<claim>", '
            '"confidence": 0.0}], "evidence": [{"source_uri": "<url>", '
            '"title": "", "source_type": ""}]}'
        ),
    }


# Capability ranking (maintainer 2026-12-20): when the claimable queue falls
# below RANK_LOW the maintenance pass queues work up to RANK_TARGET, shared
# between workstreams. The instruction of 2026-12-26 (section 12.2) weights AC
# compute 40 engineering design, 20 corrective engineering, 20 review and
# verification, 15 targeted technical research, 5 general discovery and
# maintenance. The first three are the pack drafts and stage reviews, queued by
# the draft run and claimed first. This step supplies the other two, as weights
# for work that is needed, never to fill a quota: "packs" asks what the AC designs
# being drafted and their technologies need; "rationalisation" reviews
# technologies. Capability reviews are not repeated (section 12.4). Design
# discovery resumes at a modest share (maintainer 2026-12-27): the woodshop,
# then aquaponics. The other topic workstreams of the allocation of 2026-12-19
# stay known, at no share: RANK_SHARES can still name them.
WORKSTREAM_SHARES = {"packs": 15, "rationalisation": 5, "woodshop": 3, "aquaponics": 2,
                     "library": 0, "economics": 0, "exploratory": 0}
#: Capabilities of a named workstream, by code prefix. Packs are the
#: capabilities of AC build-pack designs; library and economics work on
#: woodshop, pack and aquaponics capabilities; exploratory on the rest;
#: rationalisation reviews technologies anywhere.
WORKSTREAM_PREFIXES = {"woodshop": ("ws-", "timber-"),
                       "aquaponics": ("food-aquaculture", "food-soilless-cultivation")}
PACK_PREFIX = "ac-bp-"
#: The order in which capabilities' technologies are researched (instruction
#: of 2026-12-26, targeted closure): the aquaponics process technologies, then
#: agricultural production, workshop equipment and locally made materials;
#: any other capability after them.
RANK_SYSTEMS = (
    ("proc-aeration", "proc-solid-liquid-separation", "proc-biological-treatment",
     "food-aquaculture", "food-soilless-cultivation"),
    ("food-", "soil-", "feed-"),
    ("ws-", "mech-", "timber-"),
    ("mat-",),
)


def rank_system(code: str) -> int:
    """The place of a capability in RANK_SYSTEMS."""
    return next((n for n, prefixes in enumerate(RANK_SYSTEMS) if code.startswith(prefixes)),
                len(RANK_SYSTEMS))
RANK_LOW, RANK_TARGET = 25, 45
#: A queued job older than this is not reaching a worker: it is not work in hand, so
#: it does not hold the ranking step off (maintainer 2026-12-27). The step still
#: stops while all queued work, starved included, is twice RANK_TARGET.
RANK_STALE_HOURS = 48
RANK_PRIORITY = 0.7
RANK_MIN_FINDINGS = 5  # fewer findings on a subject than this asks again
RANK_PER_CAPABILITY = 2  # items per capability per pass
RANK_WINDOW_DAYS = 7  # the work the allocation is balanced over
RANK_NOMINAL_HOURS = 1.5  # a job not yet started counts as this many job hours
RANK_IDLE_DAYS = 30  # idle time counts up to this; never worked counts as this

_FINDINGS = (" Return each value as a finding with its source; an answer with no "
             "findings is not usable.")
RANK_QUESTIONS = {
    "technology": ("{name}: measured performance, limits, failure modes, maintenance and "
                   "costs at household or small-workshop scale in a cold climate, from tests, "
                   "field reports, manuals and extension guidance." + _FINDINGS),
    "capability": ("{name}: the technologies and designs that meet it at household or "
                   "small-workshop scale, with measured performance, costs and failure modes, "
                   "judged against the acceptance criteria of the maps that need it." + _FINDINGS),
    "pack": ("Build pack {name} ({technology}): the standards, test methods, load or "
             "performance data and recorded failures that apply to it, and published designs "
             "to compare it with." + _FINDINGS),
    "library": ("Public-domain and openly licensed manuals, bulletins and plans on {name} "
                "(Project Gutenberg, Internet Archive, USDA, Canada Plan Service, Practical "
                "Action, Runeberg, DIGAR): titles, identifiers, copyright status and what each "
                "gives." + _FINDINGS),
    "article": ("{name}: how it works, when to choose it over the alternatives, its performance "
                "and limits, its hazards and safe use, and how it is used and maintained at "
                "household or small-workshop scale, from manuals, standards, extension guidance, "
                "tests and field reports, each value with the page, table or section it is on."
                + _FINDINGS),
    "economics": ("{name} at small scale in Estonia and the Nordic countries: prices in EUR "
                  "of equipment, materials and services with shop or source and date, running "
                  "costs, and labour time." + _FINDINGS),
}


def rank_shares() -> dict[str, float]:
    """Workstream shares, summing to 1. RANK_SHARES ("name=N,...") replaces
    the allocation."""
    shares = dict(WORKSTREAM_SHARES)
    env = os.environ.get("RANK_SHARES")
    if env:
        shares = {k.strip(): float(v) for k, v in
                  (part.split("=", 1) for part in env.split(",") if "=" in part)}
        shares = {k: v for k, v in shares.items() if k in WORKSTREAM_SHARES and v > 0}
    shares = {k: v for k, v in shares.items() if v > 0}
    total = sum(shares.values()) or 1
    return {k: v / total for k, v in shares.items()}


def rank_levels() -> tuple[int, int]:
    """(RANK_LOW, RANK_TARGET), each overridable by its environment variable;
    a target of 0 turns the ranking step off."""
    return (int(os.environ.get("RANK_LOW", RANK_LOW)),
            int(os.environ.get("RANK_TARGET", RANK_TARGET)))


_SCORES_FORMAT = (
    '{"need_severity_reach": 0.0, "effectiveness": 0.0, "ease": 0.0, '
    '"cost": 0.0, "practicality": 0.0, "evidence": 0.0}'
)


def review_input(project: dict, review_number: int) -> dict[str, Any]:
    """Go/no-go review of an admitted project (policy section 4b).
    ``project`` carries its brief, latest assessment, findings, sources
    and earlier reviews' gaps."""
    last = review_number >= MAX_REVIEWS
    return {
        "project": project["name"],
        "project_code": project["code"],
        "serves": project.get("serves") or [],
        "layer": project["layer"],
        "summary": project["summary"],
        "review_number": review_number,
        "max_reviews": MAX_REVIEWS,
        **({"capability": project["capability"]} if project.get("capability") else {}),
        **({"need_brief": project["brief"]} if project.get("brief") else {}),
        "assessment": project["assessment"],
        "findings": project["findings"],
        "sources": project["sources"],
        "earlier_gaps": project.get("earlier_gaps") or [],
        "instructions": (
            "Decide whether this project deserves a full build pack: a priced "
            "bill of materials, design files (CAD, schematics, PCB, firmware), "
            "assembly steps and a test procedure, so someone can build it "
            "(for a software or data project: what it takes to deploy and run "
            "it). Use the research findings above and check anything material "
            "against the sources. Re-score each dimension from 0 to 1 with "
            "the evidence now available (same meanings as the assessment). "
            + ("In fit, say how the project meets the criteria of the capability "
               "maps that use its capability, and which of the capability's failure "
               "modes it guards against "
               if project.get("capability") else
               "In fit, say how the project meets the need brief's requirements ")
            + "(met, partly, missed, unknown). Choose decision 'build' when the "
            "case is compelling: a real need, credible effectiveness, and "
            "enough public design material to document a full build; 'park' "
            "when the evidence undermines it or no build is possible from "
            "public material; 'continue' only when up to 3 specific questions "
            "would settle the decision"
            + (" (this is the last review: decide build or park)" if last else "")
            + ". List gaps: what the upstream project does not document, "
            + "most important first. "
            + "List climates, revising the assessment's with the evidence now "
            + "available. " + _CLIMATE_GUIDE + " "
            + _COMMON
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "review": {"decision": '
            '"build|continue|park", "scores": ' + _SCORES_FORMAT + ', "fit": '
            '"<requirement by requirement>", "rationale": "<why this '
            'decision>", "gaps": ["<undocumented item>"], "questions": '
            '["<question, only for continue>"], "climates": ["cold"]}, '
            '"evidence": [{"source_uri": "<url>", "title": "", '
            '"source_type": ""}]}'
        ),
    }


_SECTION_TASKS = {
    "bom": (
        "Produce the complete bill of materials for building one unit: every "
        "part, material and consumable with specification, quantity, unit "
        "cost and currency, a supplier or datasheet link where you found one, "
        "and alternatives that are easier to source locally. Start from the "
        "project's own BOM files where they exist and complete them; state "
        "the cost basis (supplier, region, date). Leave unit_cost null "
        "rather than guess.",
        '{"items": [{"part": "", "quantity": 1, "spec": "", "unit_cost": '
        'null, "currency": "USD", "source_uri": "<url or null>", '
        '"alternatives": ""}], "total_cost": null, "currency": "USD", '
        '"cost_basis": "", "gaps": ["<missing item>"]}',
    ),
    "design": (
        "Index every design file needed to build the project: CAD models, "
        "drawings, schematics, PCB layouts, firmware and data. For each git "
        "repository give its https clone URL, the commit you inspected (the "
        "full hash of the default branch head) and its licence (SPDX id "
        "where possible, 'unknown' if none is stated). For each file give a "
        "direct https download link (for GitHub, a raw or release link "
        "pinned to that commit), its kind and format, and its licence. Do "
        "not download or modify anything; just index it.",
        '{"repositories": [{"url": "https://...", "commit": "<sha>", '
        '"licence": "CERN-OHL-S-2.0"}], "files": [{"name": "", "kind": '
        '"cad|schematic|pcb|firmware|drawing|document|data|other", "uri": '
        '"https://...", "format": "STEP", "licence": ""}], "gaps": '
        '["<missing file>"]}',
    ),
    "assembly": (
        "Write the assembly procedure for one unit as ordered steps, each "
        "with enough detail to follow and any safety precaution; list the "
        "tools and skills needed and a realistic time estimate. Base it on "
        "the project's own instructions and builders' reports; where the "
        "upstream instructions skip a step, fill it only from a cited "
        "source and say so.",
        '{"tools": [""], "skills": [""], "time_estimate": "<one or two '
        'sentences>", "steps": '
        '[{"step": "", "detail": "", "safety": ""}], "gaps": ["<undocumented '
        'step>"]}',
    ),
    "test": (
        "Write how to check a finished unit works and is safe: acceptance "
        "criteria tied to the need brief's requirements (criterion, test "
        "method, target value), safety checks, and known failure modes with "
        "their effect and mitigation (from field reports, issues and "
        "forums). Prefer published test standards where they exist.",
        '{"acceptance": [{"criterion": "", "method": "", "target": ""}], '
        '"safety": [""], "failure_modes": [{"mode": "", "effect": "", '
        '"mitigation": ""}], "gaps": ["<untested item>"]}',
    ),
}


#: Software and data projects stay in the catalogue; their build pack
#: documents a working deployment (maintainer decision 2026-10-07).
_SOFTWARE = (
    "If the project is software or data rather than a physical device, "
    "document a working deployment instead: the bill of materials is the "
    "hardware, hosting and services it needs, with their costs; the design "
    "files are its source repositories, data downloads and configuration; "
    "assembly is installation and deployment; test is verifying a running "
    "instance."
)


def build_input(project: dict, section: str) -> dict[str, Any]:
    """One section of a build pack (policy section 4c)."""
    task, fmt = _SECTION_TASKS[section]
    return {
        "project": project["name"],
        "project_code": project["code"],
        "category": project["category"],
        "section": section,
        "summary": project["summary"],
        **({"capability": project["capability"]} if project.get("capability") else {}),
        **({"need_brief": project["brief"]} if project.get("brief") else {}),
        "fit": project.get("fit") or "",
        "sources": project["sources"],
        "instructions": (
            f"Build pack, section '{section}', for this open-source project. "
            f"{task} {_SOFTWARE} List gaps: what the upstream project does not "
            f"document for this section. {_COMMON}"
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "build": ' + fmt + ', "evidence": '
            '[{"source_uri": "<url>", "title": "", "source_type": ""}]}'
        ),
    }


KNOWLEDGE_KEYS = ("conclusions", "recommended_design", "alternatives", "resolved", "open")
QUESTION_TRIAGE = ("answered", "duplicate", "dropped", "open")
FINDING_REVISIONS = ("superseded", "disputed")
#: Job types that receive what Applied Commons already knows when claimed
#: (maintainer decision 2026-12-12: research builds on earlier research).
#: How Applied Commons classifies knowledge (semantic consolidation
#: 2026-12-14, section 6), added at claim to every job that researches or
#: proposes records.
ENTITIES = (
    "How Applied Commons classifies knowledge: a need is an underlying human "
    "requirement; a capability map combines the capabilities one outcome "
    "requires; a capability is a function, named without a technology (for "
    "example 'Lift water from a well'); a technology is a technical method that "
    "provides a capability (a hand pump); an engineering project is a specific "
    "design that realises a technology. Equipment, materials, processes, "
    "standards and sources support these, and technical domains only classify "
    "them. Enrich an existing record before proposing a new one, and name the "
    "existing record a finding belongs to. Never propose a capability that names "
    "a technology, a duplicate of an existing record, or a project only to fill "
    "a category. Buying, sharing, restoring or contracting an existing solution "
    "is a valid answer and needs no new engineering project.")


def admission_needs_map() -> bool:
    """Admit only a project that realises a capability on an approved map
    (semantic consolidation 2026-12-14, directive section 6: research
    addresses an existing capability requirement). ADMIT_OFF_MAP=1 lifts it."""
    return os.environ.get("ADMIT_OFF_MAP", "").strip().lower() not in ("1", "true", "yes")


KNOWING = (LITERATURE, ASSESSMENT, REVIEW)

#: The text before the closeout (2026-12-17), replaced in jobs queued with it.
_KNOWN_BEFORE = (
    " 'known' is what Applied Commons already holds: this project's findings "
    "(with ids), findings from other projects that implement the same "
    "capability, the consolidated conclusions of their reviews, and the "
    "questions already answered. Build on it. Do not repeat a known finding: "
    "add only what is new. Concluding that nothing new was found, or that the "
    "known findings already settle the matter, is a valid result: then return "
    "no findings and say so in the summary. If a source you retrieved shows a "
    "known finding is wrong, outdated or wrongly attributed, list it in "
    "revisions (finding_id, status superseded or disputed, reason, source_url)."
)
_KNOWN_MARK = "'known' is what Applied Commons already holds"
_KNOWN = (
    " 'known' is what Applied Commons already holds about this research's subject "
    "(known.subject): its findings (with ids) and assessments; in known.inherited, "
    "what holds for the records it realises, specialises, contains or depends on, each "
    "with its path, when it applies (applies) and the sources its research read; and "
    "the questions already answered. Inherited knowledge holds only as its applies "
    "says. Approval, safety certification, physical validation, evidence grades and "
    "unsourced figures are never inherited (known.withheld counts them): establish "
    "those for this subject from sources. Build on it. Do not repeat a known finding: "
    "add only what is new. Concluding that nothing new was found, or that the "
    "known findings already settle the matter, is a valid result: then return "
    "no findings and say so in the summary. If a source you retrieved shows a "
    "known finding is wrong, outdated or wrongly attributed, list it in "
    "revisions (finding_id, status superseded or disputed, reason, source_url)."
)
KNOWN_INSTRUCTIONS = {
    LITERATURE: _KNOWN,
    ASSESSMENT: _KNOWN + (
        " Propose a question only if its answer would change whether or how this "
        "project is used and the known findings do not answer it; none is a "
        "valid answer."),
    REVIEW: _KNOWN + (
        " Consolidate in 'knowledge': conclusions (what the evidence now "
        "establishes about this technology, each with its source), "
        "recommended_design (which design or configuration you recommend and "
        "why), alternatives, resolved (uncertainties now settled) and open "
        "(those that remain and matter). Triage known.questions in "
        "question_status: each {id, status} with status answered (the known "
        "findings answer it), duplicate, dropped (would not change a decision) "
        "or open (worth researching)."),
}
KNOWN_FORMAT = {
    LITERATURE: ', "revisions": [{"finding_id": 0, "status": "superseded|disputed", '
                '"reason": "", "source_url": "<url>"}]',
    ASSESSMENT: ', "revisions": [{"finding_id": 0, "status": "superseded|disputed", '
                '"reason": "", "source_url": "<url>"}]',
    REVIEW: ', "revisions": [{"finding_id": 0, "status": "superseded|disputed", '
            '"reason": "", "source_url": "<url>"}], "review_knowledge": {"conclusions": '
            '[""], "recommended_design": "", "alternatives": [""], "resolved": [""], '
            '"open": [""]}, "question_status": [{"id": 0, "status": '
            '"answered|duplicate|dropped|open"}]',
}


def with_knowledge(job_type: str, payload: dict, known: dict) -> dict:
    """A literature, assessment or review job's input with what Applied
    Commons knows now, and the instructions to build on it (added once)."""
    payload = dict(payload)
    payload["known"] = known
    text = payload.get("instructions") or ""
    if _KNOWN_BEFORE in text:
        payload["instructions"] = text.replace(_KNOWN_BEFORE, _KNOWN)
    elif _KNOWN_MARK not in text:
        payload["instructions"] = text + KNOWN_INSTRUCTIONS[job_type]
        fmt = payload.get("output_format") or ""
        if fmt.endswith("}"):
            payload["output_format"] = fmt[:-1] + KNOWN_FORMAT[job_type] + "}"
    return payload


def review_outcome(layer: int, review: Review, review_number: int,
                   ) -> tuple[str, float, str]:
    """The decision on a review: ``build``, ``continue`` or ``park``, the
    composite and the reason. The reviewer's reasoned decision stands; the
    composite orders work and decides nothing (maintainer decision
    2026-12-12). A 'continue' with no questions or no reviews left parks;
    the maintainer can steer either way."""
    composite = composite_score(layer, review.scores)
    if review.decision == "build":
        return "build", composite, "review recommends build"
    if review.decision == "continue":
        if review_number < MAX_REVIEWS and review.questions:
            return "continue", composite, "review asks for more evidence"
        return "park", composite, (f"review {review_number} asks for more evidence "
                                   "with no questions or reviews left")
    return "park", composite, "review recommends parking"


#: Admission needs a credible case on these; the remaining requirements
#: (demonstration, burden removed, practical independence) may still be
#: unknown — they are what the admitted project's research investigates.
ADMISSION_REQUIRED = ("need", "baseline", "improvement")


def admission_case_made(requirements: dict[str, str]) -> bool:
    return all(
        requirements.get(key, "").strip()
        and requirements[key].strip().lower() != "unknown"
        for key in ADMISSION_REQUIRED
    )


# ---------------------------------------------------------------------------
# Project relations (policy section 4f)
# ---------------------------------------------------------------------------


class Relation(BaseModel):
    a: str = Field(min_length=1, max_length=120)
    b: str = Field(min_length=1, max_length=120)
    kind: str
    why: str = Field(min_length=5, max_length=500)

    @field_validator("a", "b")
    @classmethod
    def _code(cls, value):
        return value.strip()

    @field_validator("kind")
    @classmethod
    def _kind(cls, value):
        value = str(value).strip().lower().replace("_", "-").replace(" ", "-")
        if value not in RELATION_KINDS:
            raise ValueError(f"relation kind must be one of {', '.join(RELATION_KINDS)}")
        return value


class RelationsResult(BaseModel):
    relations: list[Relation] = Field(max_length=200)


def relations_input(projects: list[dict], existing: list[dict]) -> dict[str, Any]:
    return {
        "projects": projects,
        "existing_relations": existing,
        "instructions": (
            "Applied Commons catalogues open hardware and software projects "
            "that meet human needs (housing, water, food, health and more) and "
            "the technical domains they draw on (energy, manufacturing, "
            "communications and more). Relate the projects below to each other, so that a "
            "reader of one project finds the others it depends on or competes "
            "with. Kinds: uses (a needs, or is built with, b: a house design "
            "cut on a CNC router uses that router); enables (a makes b possible "
            "or cheaper without being part of it: a solar charge controller "
            "enables an off-grid fridge); alternative (a and b meet the same "
            "need in different ways); part-of (a is a component or subsystem "
            "of b). Relate projects across categories as well as within them; "
            "cross-category links (a technical-domain project and the needs it "
            "serves) are the "
            "most useful. Refer to projects only by the codes given; say why "
            "in one sentence. Do not repeat existing_relations. Prefer up to "
            "100 strong relations over many weak ones. Work from the catalogue; "
            "check a project's page only when unsure. Never invent projects or "
            "relations."
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "relations": [{"a": "<project code>", '
            '"b": "<project code>", "kind": "uses|enables|alternative|part-of", '
            '"why": ""}], "evidence": []}'
        ),
    }


# ---------------------------------------------------------------------------
# Progress towards done per need (policy section 4h)
# ---------------------------------------------------------------------------


class MetBy(BaseModel):
    code: str = Field(min_length=1, max_length=120)
    how: str = Field(default="", max_length=500)


class RequirementProgress(BaseModel):
    requirement: int = Field(ge=1, le=10)
    level: str
    met_by: list[MetBy] = Field(default_factory=list, max_length=10)
    gap: str = Field(default="", max_length=800)

    @field_validator("level")
    @classmethod
    def _level(cls, value):
        value = str(value).strip().lower().replace(" ", "-")
        if value not in LEVELS:
            raise ValueError(f"level must be one of {', '.join(LEVELS)}")
        return value


class ProgressResult(BaseModel):
    progress: list[RequirementProgress] = Field(min_length=1, max_length=10)


def progress_input(category: dict, requirements: list[str], projects: list[dict],
                   modules: list[dict], systems: list[dict]) -> dict[str, Any]:
    return {
        "category": category["name"],
        "requirements": [{"requirement": n, "text": text}
                         for n, text in enumerate(requirements, 1)],
        "projects": projects,
        "modules": modules,
        "systems": systems,
        "instructions": (
            "Applied Commons tracks how close each human need is to being "
            "solved by open, buildable solutions. For each numbered requirement "
            f"of the need '{category['name']}', say which of the projects, "
            "modules and systems below meet it (by code) and how, and what gap "
            "remains. Levels: none (nothing below meets it); candidate (a "
            "project claims to meet it); documented (a project with a complete "
            "build pack under an open or share-alike licence meets it); "
            "designed (a module or system of Applied Commons' modular set "
            "meets it); field-tested (a module tested in the real world meets "
            "it). Give the highest level the evidence below supports; the "
            "orchestrator lowers any level the records do not bear out. Judge "
            "each requirement on its own wording, strictly: a project that "
            "helps but does not meet the stated figure does not meet it. Work "
            "only from the material below."
        ),
        "output_format": (
            '{"summary": "<one paragraph: how close the need is to solved and '
            'the biggest gaps>", "progress": [{"requirement": 1, "level": '
            '"none|candidate|documented|designed|field-tested", "met_by": '
            '[{"code": "<project, module or system code>", "how": ""}], "gap": ""}], '
            '"evidence": []}'
        ),
    }


# ---------------------------------------------------------------------------
# Build pack safety review (policy section 4i)
# ---------------------------------------------------------------------------

SAFETY = "safety-review"
SAFETY_PRIORITY = 0.8
HAZARD_KINDS = ("electrical", "battery", "gas-combustion", "pressure", "heat-fire",
                "structural", "water-food", "chemical", "mechanical",
                "biological-medical", "radio", "other")
SEVERITIES = ("low", "medium", "high")
VERDICTS = ("ok", "controls-needed", "qualified-person", "do-not-build")
#: Hazards that need a qualified person when severe (mains or high-current
#: electricity, gas, pressure vessels, load-bearing structures, medical use).
QUALIFIED_KINDS = ("electrical", "gas-combustion", "pressure", "structural",
                   "biological-medical")


class Hazard(BaseModel):
    kind: str = "other"
    hazard: str = Field(min_length=5, max_length=800)
    severity: str = "medium"
    standards: list[str] = Field(default_factory=list, max_length=8)
    controls: list[str] = Field(default_factory=list, max_length=10)
    covered: bool = False

    @field_validator("kind")
    @classmethod
    def _kind(cls, value):
        value = str(value or "").strip().lower()
        return value if value in HAZARD_KINDS else "other"

    @field_validator("severity")
    @classmethod
    def _severity(cls, value):
        value = str(value or "").strip().lower()
        return value if value in SEVERITIES else "medium"

    @field_validator("standards", "controls")
    @classmethod
    def _texts(cls, items):
        return [str(i)[:300] for i in items]


class SafetyReview(BaseModel):
    verdict: str
    summary: str = Field(min_length=20, max_length=3000)
    hazards: list[Hazard] = Field(default_factory=list, max_length=20)

    @field_validator("verdict")
    @classmethod
    def _verdict(cls, value):
        value = str(value).strip().lower()
        if value not in VERDICTS:
            raise ValueError(f"verdict must be one of {list(VERDICTS)}")
        return value

    @model_validator(mode="after")
    def _floor(self):
        """The verdict is never milder than the hazards listed: an uncovered
        medium or high hazard needs controls, and a high one of a kind in
        QUALIFIED_KINDS needs a qualified person."""
        floor = "ok"
        for h in self.hazards:
            if h.severity == "high" and h.kind in QUALIFIED_KINDS:
                floor = max(floor, "qualified-person", key=VERDICTS.index)
            elif h.severity != "low" and not h.covered:
                floor = max(floor, "controls-needed", key=VERDICTS.index)
        self.verdict = max(self.verdict, floor, key=VERDICTS.index)
        return self


class SafetyResult(BaseModel):
    safety: SafetyReview


def safety_input(project: dict, build: dict) -> dict[str, Any]:
    return {
        "project": project["name"],
        "summary": project.get("summary") or "",
        "climates": project.get("climates") or [],
        "build_pack": build,
        "instructions": (
            "Safety review of this build pack before anyone builds it, for "
            "Applied Commons' field trials and for the people who will build it "
            "in homes, farms and villages, often without specialist help. List "
            "each hazard in building, installing, using or maintaining it: "
            "electrical (mains, high current, earthing), battery (fire, thermal "
            "runaway), gas-combustion (leaks, carbon monoxide), pressure, "
            "heat-fire, structural (collapse, falls, lifting), water-food "
            "(potable water, food contact, contamination), chemical, mechanical "
            "(moving parts, cutting), biological-medical (infection, use on "
            "patients), radio (licensing, exposure). For each: severity (low, "
            "medium, high), the established standards that govern it (ISO, IEC, "
            "EN, AS/NZS, or national codes), the controls needed, and whether "
            "the build pack already covers it (covered). verdict: ok (no "
            "significant hazard), controls-needed (safe with the listed "
            "controls), qualified-person (a step needs a licensed or qualified "
            "person, such as mains wiring, gas fitting, pressure vessels, "
            "load-bearing structures or medical use) or do-not-build (unsafe "
            "as designed). Be concrete and brief; do not pad with generic "
            "advice. " + _COMMON
        ),
        "output_format": (
            '{"summary": "<one paragraph>", "safety": {"verdict": '
            '"ok|controls-needed|qualified-person|do-not-build", "summary": "", '
            '"hazards": [{"kind": "electrical|battery|gas-combustion|pressure|'
            'heat-fire|structural|water-food|chemical|mechanical|'
            'biological-medical|radio|other", "hazard": "", "severity": '
            '"low|medium|high", "standards": ["IEC 60364"], "controls": [""], '
            '"covered": false}]}, "evidence": [{"source_uri": "<url>", '
            '"title": "", "source_type": ""}]}'
        ),
    }
