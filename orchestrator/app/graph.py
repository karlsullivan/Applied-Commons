"""Civilisation Capability Graph (policy section 4k and capability-graph.md;
maintainer decision 2026-10-21).

Below the existing layer and category model: need records with their
baseline and improvement thresholds; capabilities, which are what a
community must be able to do to meet them, linked to the categories and
needs they serve and to the capabilities they require; implementations,
which are ways of providing a capability; sources with provenance and
licence; and assessments, which are claims about a record, each with an
evidence state and its source.

Three axes are kept apart: the Maslow layer (why it matters, from the
category), the bootstrap level B0-B7 (what it takes to make) and the
evidence maturity E0-E5 (how well it is shown to work).

Everything arrives as a candidate graph update. A need, capability or
implementation is authoritative only once approved, and an update never
changes a decided one: new information about it arrives as assessments.
The architecture is locked (controlling instruction 2026-12-15, section 3):
an update from anyone but the maintainer may add implementations, sources
and assessments, but its needs, maps, capabilities, links and dependencies
are held in quarantine (kept in the update's payload, applied to nothing)
until the maintainer posts them; so are relations between technologies, a
technology's secondary capabilities and the pack revisions of designs. Only a request carrying the maintainer token
may post as the maintainer (main.require_maintainer).
An implementation is a technology or an engineering design, stated in its
kind (migration 035), never read from an empty technology: a design names a
live technology, or it is not stored. A technology may specialise another,
to any depth, never in a cycle.
A claim marked SUPPORTED needs an independent source, otherwise it is kept
as INFERRED; Applied Commons' own publications never count as independent
evidence. An implementation's evidence maturity is the level its sourced
evidence supports, E0 without any, whatever is claimed for it.
"""

from __future__ import annotations

import re
from typing import Any, ClassVar

from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field, field_validator, model_validator

import acceptance
import research
from modular import _Clipped

STATES = ("SUPPORTED", "INFERRED", "UNKNOWN", "CONFLICTED")
SOURCE_TYPES = ("mediawiki", "git", "book_manual", "technical_collection",
                "established_engineering", "standard", "web", "other")
QUALITY = ("low", "medium", "high", "unknown")
AUTHORITY = ("standards-body", "peer-reviewed", "established-reference", "manufacturer",
             "practitioner", "community", "applied-commons", "unknown")
DERIVATIVE = ("none", "excerpt", "summary", "derivative", "copy")
#: Source families that are Applied Commons' own publications (section 32).
OWN_FAMILIES = ("applied-commons", "ac-wiki", "applied-commons-wiki")
#: Where Applied Commons publishes, so a cited page of its own is never read
#: as independent evidence, whatever family it is filed under (section 19).
OWN_URIS = re.compile(r"(?i)(karlsullivan\.github\.io|github\.com/karlsullivan)/applied-commons")
#: A capability is a function; buying is supply (external_dependencies), and a
#: product, brand or place is a technology or design (section 2.3).
ACQUISITION = re.compile(r"(?i)^(obtain|buy|purchase|procure|acquire)\b")
BASELINE = ("unknown", "unmet", "partial", "met")
PATHWAYS = ("purchase", "salvage", "recondition", "fabricate", "bootstrap",
            "experimental", "practice", "other")
ROLES = ("candidate_implementation", "baseline", "alternative")
RELEVANCE = ("required", "supporting")
#: 'feedback' is a production or exchange loop (timber feeds the workshop
#: that converts it): never a prerequisite, so it may close a cycle.
DEPENDENCY_KINDS = ("requires", "benefits-from", "feedback")
#: What an implementation is (migrations 035, 036): stated, never inferred. A
#: reference is a publication or design tool about a technology: it names
#: its technology as a design does, and is never built.
KINDS = ("technology", "design", "reference")
#: The kinds that name the technology they realise or are about.
REALISING = ("design", "reference")
#: Typed relations between technologies (technology_relations).
RELATION_KINDS = ("composed-of", "enabled-by", "alternative-to", "manufactured-with",
                  "maintained-with")
#: The state of a design's pack revision (design_revisions).
REVISION_STATES = ("draft", "released", "superseded", "withdrawn")
#: How a capability can be had (capability routes). A route is a way of
#: getting the service, not a design: designs stay implementations.
ACCESS_MODES = ("manual", "purchase", "hire", "service", "shared", "restore", "fabricate",
                "practice", "other")
#: Capability maps (needs.map, maintainer handovers 2026-12-13).
MAP_LEVELS = ("minimum", "baseline", "improved")
#: Where a threshold comes from: an AC planning proposal, an external
#: source, a legal requirement, or a measured result.
THRESHOLD_BASIS = ("ac-proposed", "external", "legal", "measured")
MAP_FAMILIES = ("first-wave", "physical", "service", "organisation")
MAP_KEY = r"^CM-[A-Z]{2,20}$"
NODE_KEY = r"^[A-Z][A-Z0-9]{0,7}[0-9]{2}$"
#: Map QA release 2026-12-13. How a value is known: evidenced, calculated
#: from evidenced inputs, estimated, assumed for a stated scenario, unknown,
#: or not applicable (acceptance.VALUE_STATES).
VALUE_STATES = acceptance.VALUE_STATES
COMPARE = tuple(acceptance.COMPARE)
SET_KEY = r"^[a-z0-9][a-z0-9-]{1,39}$"
SITE_KEY = r"^[a-z0-9][a-z0-9-]{1,59}$"
#: When a dependency applies: to set the capability up, to build it, to
#: run it, to maintain it, for consumables and replacements, for permits,
#: for competence, or to recover after a failure ('' = not stated).
DEPENDENCY_PHASES = ("", "establishment", "construction", "operating", "maintenance",
                     "consumable", "regulatory", "competency", "emergency")
#: What a route can be compared on (release section 7); every value has a state.
ROUTE_PARAMETERS = ("inputs", "outputs", "capacity", "quality", "yield", "capital_cost",
                    "operating_cost", "maintenance", "operating_life", "utilisation",
                    "external_dependencies", "environmental_constraints", "economic_value")
LICENCE_CLASSES = ("open", "share-alike", "non-commercial", "restricted", "none", "unknown")
CONFIDENCE = ("low", "medium", "high", "unknown")
DEPENDENCY_LEVELS = ("none", "low", "medium", "high", "unknown")
RESILIENCE = ("grid_dependency", "electronics_dependency", "specialist_dependency",
              "supply_chain_dependency")
REQUIRES = ("materials", "tools", "skills", "energy", "infrastructure", "knowledge")
COMPARISON = ("bootstrap_difficulty", "capital", "energy", "materials", "skills", "time",
              "productivity", "precision", "repairability", "external_dependencies",
              "supply_chain_dependency", "self_reproduction", "field_history")
#: Categories whose records need an independent check before approval,
#: like anything marked safety-critical (section 18: medical material).
MEDICAL = ("Physical and mental health", "Reproductive and early-life needs")

BOOTSTRAP = {
    0: "human labour and natural or local materials",
    1: "basic hand tools, forge, simple workshop",
    2: "casting and basic machine tools",
    3: "general-purpose machine shop",
    4: "precision workshop, motors, hydraulics, instrumentation",
    5: "industrial production systems",
    6: "advanced industry, electronics, optics, sophisticated materials",
    7: "globally interdependent high technology",
}
MATURITY = {
    0: "concept",
    1: "prototype",
    2: "independently replicated",
    3: "field deployed",
    4: "established engineering",
    5: "industrial commodity",
}
#: The validation questions asked of every implementation (section 11).
VALIDATION = {
    "built": "Has it physically been built?",
    "built_repeatedly": "Has it been built more than once?",
    "independently_reproduced": "Has someone independent reproduced it?",
    "real_world_operation": "Has it operated under real-world conditions?",
    "operating_duration": "For how long?",
    "measured_performance": "Are performance claims measured?",
    "independently_verified": "Are results independently verified?",
    "failures_documented": "Are failures documented?",
    "maintenance_experience": "Is maintenance experience available?",
    "conventional_alternative": "Is there an established conventional alternative?",
    "improves_on_alternative": "Does this implementation materially improve upon it?",
    "next_level_evidence": "What evidence is required to move to the next maturity level?",
}
#: Assessment attributes holding a bootstrap or maturity range.
RANGES = {"bootstrap_level": ("B", 7), "evidence_maturity": ("E", 5)}

#: The risk matrix (maintainer 2026-12-22). A capability or technology is
#: rated on two scales and the product gives its class. The question is the
#: same at each level and is asked of the record as it stands: if what this
#: record says is wrong, or is done as it says by a competent person, what is
#: the worst credible harm, and how likely is it. A capability is a scope and
#: is rated on the hazards of its kind of work; a technology on its own
#: hazards and operating conditions; a design carries its own risk
#: assessment in its pack; an installation is assessed where it stands.
#: A rating is an assessment (attributes risk.severity and risk.likelihood)
#: and the record's rating is the maintainer's latest. High is the class that
#: needs an independent review before approval: the safety_critical flag.
RISK_SEVERITY = {
    1: "Minor: first aid or brief discomfort, no lasting harm",
    2: "Moderate: injury or illness that needs treatment, with full recovery",
    3: "Serious: permanent injury, serious illness, or harm to several people",
    4: "Critical: death or life-threatening harm",
}
RISK_LIKELIHOOD = {
    1: "Remote: needs several failures at once or gross misuse; the work is done to codes by "
       "qualified people, or with bought certified equipment",
    2: "Unlikely: one lapse or failure could lead to it, with a warning or a barrier in between",
    3: "Possible: one ordinary lapse or failure leads to it; people act directly on what the "
       "record says, or build it themselves without an outside check",
    4: "Likely: expected at some point in normal use unless specific controls are kept working",
}
RISK_ATTRIBUTES = {"risk.severity": "S", "risk.likelihood": "L"}
RISK_CLASSES = {"low": "ordinary record", "medium": "reviewed once, its hazards recorded",
                "high": "safety-critical: independently reviewed before approval"}


def risk_level(value: Any, prefix: str) -> int | None:
    """1-4 from 'S3', 'L2' or 3; None when it is not a level of the scale."""
    m = re.fullmatch(rf"\s*{prefix}?\s*([1-4])\s*", str(value), re.I)
    return int(m.group(1)) if m else None


def risk_class(severity: int, likelihood: int) -> str:
    """Low (product 1-3), medium (4-6) or high (8-16)."""
    product = severity * likelihood
    return "low" if product <= 3 else "medium" if product <= 6 else "high"


CODE = r"^[a-z0-9][a-z0-9-]{1,79}$"
NODES = {"needs": "need", "capabilities": "capability", "implementations": "implementation"}
EDGES = ("links", "dependencies", "relations", "secondary")
EDGE_TABLES = {"links": "capability_links", "dependencies": "capability_dependencies",
               "relations": "technology_relations", "secondary": "technology_capabilities"}


# ---------------------------------------------------------------------------
# Parsing helpers: model output is normalised, not rejected, where the
# meaning is clear; an unclear value becomes unknown.
# ---------------------------------------------------------------------------

def _choice(value: Any, options: tuple[str, ...], default: str) -> str:
    text = str(value or "").strip().lower().replace(" ", "-")
    if text in options:
        return text
    text = text.replace("-", "_")
    return text if text in options else default


def _state(value: Any) -> str:
    text = str(value or "").strip().upper()
    return text if text in STATES else "UNKNOWN"


def _texts(value: Any, items: int = 30, size: int = 300) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)):
        return []
    return [str(v).strip()[:size] for v in value[:items] if str(v).strip()]


def _code(value: Any) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", str(value or "").strip().lower()).strip("-")[:80]


def parse_range(value: Any, prefix: str, top: int) -> tuple[int, int] | None:
    """B2, "B1-B3", 2, [1, 3] or {"min": 1, "max": 3} as (low, high);
    anything unclear or out of range is unknown (None)."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, dict):
        value = [value.get("min"), value.get("max", value.get("min"))]
    if isinstance(value, (list, tuple)):
        found = [parse_range(v, prefix, top) for v in value if v is not None]
        if not found or None in found:
            return None
        low, high = found[0][0], found[-1][1]
    elif isinstance(value, int):
        low = high = value
    else:
        digits = [int(d) for d in re.findall(r"\d+", str(value))]
        if not digits:
            return None
        low, high = digits[0], digits[-1]
    if not 0 <= low <= high <= top:
        return None
    return low, high


def show_range(low: int | None, high: int | None, prefix: str) -> str:
    if low is None:
        return "unknown"
    return f"{prefix}{low}" if low == high else f"{prefix}{low}-{prefix}{high}"


# ---------------------------------------------------------------------------
# A candidate graph update
# ---------------------------------------------------------------------------

class Requires(BaseModel):
    materials: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    energy: list[str] = Field(default_factory=list)
    infrastructure: list[str] = Field(default_factory=list)
    knowledge: list[str] = Field(default_factory=list)

    @field_validator("*", mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value)


class SourceIn(_Clipped):
    key: str = Field(min_length=2, max_length=200)
    family: str = Field(min_length=2, max_length=60)
    source_type: str = "other"
    title: str = Field(min_length=2, max_length=400)
    uri: str | None = Field(default=None, max_length=2000)
    revision: str | None = Field(default=None, max_length=200)
    bibliographic: dict[str, Any] = Field(default_factory=dict)
    source_quality: str = "unknown"
    source_authority: str = "unknown"
    origin: str = "external"
    license_original: str = Field(default="unknown", max_length=200)
    license_verified: bool = False
    attribution: str = Field(default="", max_length=500)
    derivative_status: str = "none"
    redistribution_allowed: bool = False

    @field_validator("family", mode="after")
    @classmethod
    def _family(cls, value):
        return _code(value) or "other"

    @field_validator("source_type")
    @classmethod
    def _type(cls, value):
        return _choice(value, SOURCE_TYPES, "other")

    @field_validator("source_quality")
    @classmethod
    def _quality(cls, value):
        return _choice(value, QUALITY, "unknown")

    @field_validator("source_authority")
    @classmethod
    def _authority(cls, value):
        return _choice(value, AUTHORITY, "unknown")

    @field_validator("derivative_status")
    @classmethod
    def _derivative(cls, value):
        return _choice(value, DERIVATIVE, "none")

    def row(self) -> dict[str, Any]:
        own = (self.family in OWN_FAMILIES or self.origin == "applied-commons"
               or bool(OWN_URIS.search(f"{self.key} {self.uri or ''}")))
        return {
            "key": self.key, "family": self.family, "source_type": self.source_type,
            "title": self.title, "uri": self.uri, "revision": self.revision,
            "bibliographic": Jsonb(self.bibliographic), "source_quality": self.source_quality,
            "source_authority": "applied-commons" if own else self.source_authority,
            "origin": "applied-commons" if own else "external",
            "license_original": self.license_original or "unknown",
            "license_verified": self.license_verified,
            "attribution": self.attribution, "derivative_status": self.derivative_status,
            # An unverified licence is never redistributable (section 34).
            "redistribution_allowed": self.redistribution_allowed and self.license_verified,
        }


class ParamIn(_Clipped):
    """One comparison value of a route (capacity, cost, life...), with how
    it is known. Units, context, currency and price date make it comparable;
    nothing is filled in that the evidence does not give."""
    value: str = Field(default="", max_length=200)
    unit: str = Field(default="", max_length=40)
    state: str = "unknown"
    basis: str = Field(default="", max_length=300)
    source: str | None = None
    context: str = Field(default="", max_length=300)
    currency: str = Field(default="", max_length=8)
    price_date: str = Field(default="", pattern=r"^(\d{4}(-\d{2}(-\d{2})?)?)?$")

    @field_validator("value", mode="before")
    @classmethod
    def _text(cls, value):
        return "" if value is None else str(value)

    @field_validator("state")
    @classmethod
    def _vstate(cls, value):
        return _choice(value, VALUE_STATES, "unknown")


class RouteIn(_Clipped):
    """One way to have a capability: done by hand, bought, hired or bought
    as a service, shared, restored, made, or a practice. It may point at an
    implementation (a design) or an AC engineering pack, and carry the
    values it is compared on (ROUTE_PARAMETERS)."""
    name: str = Field(min_length=3, max_length=200)
    access: str = "other"
    note: str = Field(default="", max_length=600)
    implementation: str | None = None
    pack: str | None = Field(default=None, pattern=r"^AC-BP-[A-Z]{2,6}$")
    parameters: dict[str, ParamIn] = Field(default_factory=dict)

    @field_validator("access")
    @classmethod
    def _access(cls, value):
        return _choice(value, ACCESS_MODES, "other")

    @field_validator("parameters", mode="before")
    @classmethod
    def _params(cls, value):
        value = value if isinstance(value, dict) else {}
        unknown = sorted(set(value) - set(ROUTE_PARAMETERS))
        if unknown:
            raise ValueError(f"unknown route parameters {unknown}; use {ROUTE_PARAMETERS}")
        return value

    @field_validator("implementation", mode="before")
    @classmethod
    def _impl(cls, value):
        return _code(value) if value else None


class ValueIn(_Clipped):
    """A capacity, performance, quality or reliability criterion of a level:
    the metric, its target and how the target is known. An unknown target
    names the research task that resolves it; it is never invented."""
    metric: str = Field(min_length=2, max_length=200)
    target: float | None = None
    unit: str = Field(default="", max_length=40)
    compare: str = ">="
    state: str = "unknown"
    basis: str = Field(default="", max_length=300)
    source: str | None = None
    locator: str = Field(default="", max_length=300)
    research: str = Field(default="", max_length=120)
    note: str = Field(default="", max_length=400)
    #: The situation the value applies in ('' = always), as an IF condition.
    condition: str = Field(default="", max_length=300)

    @field_validator("compare")
    @classmethod
    def _compare(cls, value):
        return value if value in COMPARE else ">="

    @field_validator("state")
    @classmethod
    def _vstate(cls, value):
        return _choice(value, VALUE_STATES, "unknown")


class UnknownIn(_Clipped):
    """An open question of a level: what is not known, why it matters, and
    the research task that resolves it."""
    question: str = Field(min_length=3, max_length=400)
    significance: str = Field(default="", max_length=300)
    research: str = Field(default="", max_length=120)


class ThresholdIn(_Clipped):
    """A service level of a map (release section 4.2): the outcome, the
    demand and operating conditions it applies to, the capacity and
    criteria it is accepted on, safety and regulatory limits in their
    jurisdiction, how it is verified, the evidence needed and what is still
    unknown. The required, conditional and alternative capabilities are the
    level's rule. The condition in words is the need's
    minimum/baseline/improved text."""
    acceptance: str = Field(default="", max_length=1000)
    basis: str = "ac-proposed"
    sources: list[str] = Field(default_factory=list, max_length=10)
    locator: str = Field(default="", max_length=300)
    note: str = Field(default="", max_length=600)
    outcome: str = Field(default="", max_length=600)
    demand: str = Field(default="", max_length=600)
    conditions: str = Field(default="", max_length=600)
    capacity: list[ValueIn] = Field(default_factory=list, max_length=12)
    criteria: list[ValueIn] = Field(default_factory=list, max_length=16)
    reliability: list[ValueIn] = Field(default_factory=list, max_length=8)
    safety: str = Field(default="", max_length=1000)
    jurisdiction: str = Field(default="", max_length=200)
    verification: str = Field(default="", max_length=1000)
    evidence: str = Field(default="", max_length=1000)
    unknowns: list[UnknownIn] = Field(default_factory=list, max_length=16)

    @field_validator("basis")
    @classmethod
    def _basis(cls, value):
        return _choice(value, THRESHOLD_BASIS, "ac-proposed")


class SetIn(_Clipped):
    """The members a PER rule ranges over: food commodities, people, journey
    classes, assets, loads..."""
    unclipped: ClassVar[tuple[str, ...]] = ("members",)
    members: list[str] = Field(min_length=1, max_length=40)
    basis: str = Field(default="", max_length=300)
    note: str = Field(default="", max_length=400)

    @field_validator("members", mode="before")
    @classmethod
    def _members(cls, value):
        items = _texts(value, 41, 120)
        if len(set(items)) < len(items):
            raise ValueError("a set member is listed twice")
        return items


class NodeIn(_Clipped):
    """A map's logical node key (W01) on a canonical capability. covers
    names, per set, the members this capability serves in this map."""
    key: str = Field(pattern=NODE_KEY)
    capability: str
    optional: bool = False
    note: str = Field(default="", max_length=600)
    covers: dict[str, list[str]] = Field(default_factory=dict)

    @field_validator("capability", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("covers", mode="before")
    @classmethod
    def _covers(cls, value):
        value = value if isinstance(value, dict) else {}
        return {str(k): _texts(v, 40, 120) for k, v in value.items()}


class RuleIn(_Clipped):
    """A level's gate (acceptance.leaves): a node key or capability code,
    or all / any / if / per of them."""
    level: str
    label: str = Field(default="", max_length=200)
    expr: Any
    note: str = Field(default="", max_length=600)


class MapIn(_Clipped):
    """A need or enabling capability developed as a capability map. Its
    structure (nodes, rules, references) is refused when over its limit,
    never cut."""
    unclipped: ClassVar[tuple[str, ...]] = ("nodes", "rules", "also_serves", "library",
                                            "sources")
    key: str = Field(pattern=MAP_KEY)
    family: str = "first-wave"
    primary: str = Field(default="", max_length=400)
    also_serves: list[str] = Field(default_factory=list, max_length=12)
    boundary: str = Field(default="", max_length=1500)
    users: str = Field(default="", max_length=600)
    geography: str = Field(default="", max_length=800)
    assumptions: list[str] = Field(default_factory=list, max_length=20)
    thresholds: dict[str, ThresholdIn] = Field(default_factory=dict)
    metrics: list[str] = Field(default_factory=list, max_length=20)
    nodes: list[NodeIn] = Field(default_factory=list, max_length=20)
    rules: list[RuleIn] = Field(default_factory=list, max_length=8)
    bootstrap: list[str] = Field(default_factory=list, max_length=20)
    external_dependencies: list[str] = Field(default_factory=list, max_length=20)
    bottlenecks: list[str] = Field(default_factory=list, max_length=20)
    candidate_packs: list[str] = Field(default_factory=list, max_length=20)
    validation_plan: list[str] = Field(default_factory=list, max_length=20)
    safety_boundary: str = Field(default="", max_length=1500)
    value: str = Field(default="", max_length=1000)
    library: list[str] = Field(default_factory=list, max_length=30)
    sources: list[str] = Field(default_factory=list, max_length=20)
    #: The sets PER rules range over (food basket, people, journeys...).
    sets: dict[str, SetIn] = Field(default_factory=dict, max_length=8)
    #: The site profile that holds site facts for this map, so universal
    #: fields stay free of one site's description (release section 11).
    site_profile: str | None = Field(default=None, pattern=SITE_KEY)

    @field_validator("family")
    @classmethod
    def _family(cls, value):
        return _choice(value, MAP_FAMILIES, "first-wave")

    @field_validator("sets", mode="before")
    @classmethod
    def _set_keys(cls, value):
        value = value if isinstance(value, dict) else {}
        bad = [k for k in value if not re.match(SET_KEY, str(k))]
        if bad:
            raise ValueError(f"set names must match {SET_KEY}: {bad}")
        return value

    @field_validator("thresholds", mode="before")
    @classmethod
    def _levels(cls, value):
        value = value if isinstance(value, dict) else {}
        return {k: v for k, v in value.items() if k in MAP_LEVELS}

    @field_validator("assumptions", "metrics", "bootstrap", "external_dependencies",
                     "bottlenecks", "candidate_packs", "validation_plan", mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value, 20, 600)


def rule_refs(expr: Any) -> list[str]:
    """Every leaf of a rule expression (all, any, if, per); a malformed
    expression is a ValueError."""
    return acceptance.leaves(expr)


def _canonical(expr: Any, keys: dict[str, str]) -> Any:
    """The expression with node keys replaced by capability codes."""
    return acceptance.rename(expr, lambda leaf: keys.get(leaf, _code(leaf)))


def check_map(m: MapIn, known: set[str], categories: set[str],
              sources: set[str]) -> tuple[dict | None, list[str]]:
    """The map as stored (rules in capability codes), or None and the
    reasons it cannot be: a node key used twice, a capability, category or
    source that does not exist, a rule that is not an all/any of known
    capabilities. A broken reference is refused, never dropped."""
    problems = []
    keys: dict[str, str] = {}
    for n in m.nodes:
        if n.key in keys:
            problems.append(f"node key {n.key} used twice")
        keys[n.key] = n.capability
        if n.capability not in known:
            problems.append(f"node {n.key}: no capability {n.capability!r}")
    if len(set(keys.values())) < len(keys):
        problems.append("one capability under two node keys")
    for name in m.also_serves:
        if name.lower() not in categories:
            problems.append(f"no category named {name!r}")
    values = [v for t in m.thresholds.values() for v in (*t.capacity, *t.criteria, *t.reliability)]
    for key in [*m.sources, *(s for t in m.thresholds.values() for s in t.sources),
                *(v.source for v in values if v.source)]:
        if key not in sources:
            problems.append(f"no source {key!r}")
    for n in m.nodes:
        for s, members in n.covers.items():
            if s not in m.sets:
                problems.append(f"node {n.key}: covers unknown set {s!r}")
                continue
            problems += [f"node {n.key}: {x!r} is not a member of set {s!r}"
                         for x in members if x not in m.sets[s].members]
    rules = []
    for r in m.rules:
        if r.level not in MAP_LEVELS:
            problems.append(f"rule level {r.level!r} is not one of {MAP_LEVELS}")
        try:
            refs = rule_refs(r.expr)
        except ValueError as exc:
            problems.append(f"rule {r.level}: {exc}")
            continue
        for ref in refs:
            if ref not in keys and _code(ref) not in known:
                problems.append(f"rule {r.level}: {ref!r} is neither a node nor a capability")
        problems += [f"rule {r.level}: per over unknown set {s!r}"
                     for s in acceptance.sets_named(r.expr) if s not in m.sets]
        rules.append({"level": r.level, "label": r.label, "note": r.note,
                      "expr": _canonical(r.expr, keys)})
    if problems:
        return None, problems
    stored = m.model_dump(mode="json")
    stored["rules"] = rules
    return stored, []


def requires_cycle(edges: list[tuple[str, str]]) -> list[str] | None:
    """A cycle of hard dependencies among (capability, requires) edges, as
    the list of codes around it, or None."""
    graph_: dict[str, list[str]] = {}
    for a, b in edges:
        graph_.setdefault(a, []).append(b)
    state: dict[str, int] = {}
    path: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = 1
        path.append(node)
        for nxt in graph_.get(node, []):
            if state.get(nxt) == 1:
                return path[path.index(nxt):] + [nxt]
            if nxt not in state:
                found = visit(nxt)
                if found:
                    return found
        path.pop()
        state[node] = 2
        return None
    for node in sorted(graph_):
        if node not in state:
            found = visit(node)
            if found:
                return found
    return None


class NeedIn(_Clipped):
    code: str = Field(pattern=CODE)
    category: str = Field(min_length=2, max_length=160)
    name: str = Field(min_length=3, max_length=200)
    desired_state: str = Field(default="", max_length=1000)
    minimum_threshold: str = Field(default="", max_length=1000)
    baseline_threshold: str = Field(default="", max_length=1000)
    improved_threshold: str = Field(default="", max_length=1000)
    improvements: list[str] = Field(default_factory=list)
    baseline_status: str = "unknown"
    baseline_note: str = Field(default="", max_length=1000)
    map: MapIn | None = None

    @field_validator("code", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("improvements", mode="before")
    @classmethod
    def _improvements(cls, value):
        return _texts(value, 20)

    @field_validator("baseline_status")
    @classmethod
    def _baseline(cls, value):
        return _choice(value, BASELINE, "unknown")

    def fields(self) -> dict[str, Any]:
        return {"name": self.name, "desired_state": self.desired_state,
                "minimum_threshold": self.minimum_threshold,
                "baseline_threshold": self.baseline_threshold,
                "improved_threshold": self.improved_threshold,
                "improvements": Jsonb(self.improvements),
                "baseline_status": self.baseline_status, "baseline_note": self.baseline_note}


class CapabilityIn(_Clipped):
    code: str = Field(pattern=CODE)
    name: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=2000)
    purpose: str = Field(default="", max_length=1000)
    requires: Requires = Field(default_factory=Requires)
    produces: list[str] = Field(default_factory=list)
    bootstrap_level: Any = None
    external_dependencies: list[str] = Field(default_factory=list)
    self_reproduction_fraction: float | None = None
    resilience: dict[str, str] = Field(default_factory=dict)
    failure_modes: list[str] = Field(default_factory=list)
    confidence: str = "unknown"
    uncertainties: list[str] = Field(default_factory=list)
    safety_critical: bool = False
    routes: list[RouteIn] = Field(default_factory=list, max_length=12)

    @field_validator("code", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("requires", mode="before")
    @classmethod
    def _requires(cls, value):
        return value if isinstance(value, dict) else {}

    @field_validator("produces", "external_dependencies", "failure_modes", "uncertainties",
                     mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value)

    @field_validator("self_reproduction_fraction", mode="before")
    @classmethod
    def _fraction(cls, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            return None
        return value if 0 <= value <= 1 else None

    @field_validator("resilience", mode="before")
    @classmethod
    def _resilience(cls, value):
        value = value if isinstance(value, dict) else {}
        return {k: _choice(value.get(k), DEPENDENCY_LEVELS, "unknown") for k in RESILIENCE}

    @field_validator("confidence")
    @classmethod
    def _confidence(cls, value):
        return _choice(value, CONFIDENCE, "unknown")

    def fields(self) -> dict[str, Any]:
        low, high = parse_range(self.bootstrap_level, "B", 7) or (None, None)
        return {"name": self.name, "description": self.description, "purpose": self.purpose,
                "requires": Jsonb(self.requires.model_dump()), "produces": Jsonb(self.produces),
                "bootstrap_min": low, "bootstrap_max": high,
                "external_dependencies": Jsonb(self.external_dependencies),
                "self_reproduction_fraction": self.self_reproduction_fraction,
                "resilience": Jsonb(self.resilience), "failure_modes": Jsonb(self.failure_modes),
                "confidence": self.confidence, "uncertainties": Jsonb(self.uncertainties),
                "safety_critical": self.safety_critical,
                "routes": Jsonb([r.model_dump(mode="json") for r in self.routes])}


class LinkIn(_Clipped):
    """A capability serves a category, or one need within it."""
    capability: str
    category: str | None = Field(default=None, max_length=160)
    need: str | None = None
    relevance: str = "required"
    note: str = Field(default="", max_length=1000)
    state: str = "INFERRED"
    source: str | None = None
    locator: str = Field(default="", max_length=300)

    @field_validator("capability", "need", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value) if value else None

    @field_validator("relevance")
    @classmethod
    def _relevance(cls, value):
        return _choice(value, RELEVANCE, "required")

    @field_validator("state", mode="before")
    @classmethod
    def _state(cls, value):
        return _state(value)


class DependencyIn(_Clipped):
    """``capability`` requires (or benefits from) ``requires``."""
    capability: str
    requires: str
    kind: str = "requires"
    note: str = Field(default="", max_length=1000)
    state: str = "INFERRED"
    source: str | None = None
    locator: str = Field(default="", max_length=300)
    #: Edges of one capability sharing a group are alternatives (ANY).
    any_group: str = Field(default="", pattern=r"^[a-z0-9-]{0,40}$")
    #: The route or situation the requirement applies to ('' = always).
    condition: str = Field(default="", max_length=300)
    #: When it applies (DEPENDENCY_PHASES; '' = not stated).
    phase: str = ""

    @field_validator("capability", "requires", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("kind")
    @classmethod
    def _kind(cls, value):
        return _choice(value, DEPENDENCY_KINDS, "requires")

    @field_validator("phase")
    @classmethod
    def _phase(cls, value):
        if value and value not in DEPENDENCY_PHASES:
            raise ValueError(f"phase must be one of {DEPENDENCY_PHASES[1:]}")
        return value

    @field_validator("state", mode="before")
    @classmethod
    def _state(cls, value):
        return _state(value)


class Answer(_Clipped):
    """An answer to one validation question (section 11)."""
    answer: str = Field(default="", max_length=600)
    state: str = "UNKNOWN"
    source: str | None = None
    locator: str = Field(default="", max_length=300)

    @field_validator("state", mode="before")
    @classmethod
    def _state(cls, value):
        return _state(value)


class ImplementationIn(_Clipped):
    code: str = Field(pattern=CODE)
    capability: str
    name: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=2000)
    pathway: str = "other"
    role: str = "candidate_implementation"
    project_id: int | None = None
    module: str | None = None
    #: 'technology', 'design' or 'reference' (migrations 035, 036). A record
    #: that names a technology is a design unless it says it is a reference;
    #: any other new record states its kind.
    kind: str | None = None
    #: The technology a design realises or a reference is about: a live
    #: technology's code.
    technology: str | None = None
    #: The technology a technology specialises (migration 035).
    parent: str | None = None
    bootstrap_level: Any = None
    evidence_maturity: Any = None
    validation: dict[str, Answer] = Field(default_factory=dict)
    comparison: dict[str, str] = Field(default_factory=dict)
    requires: Requires = Field(default_factory=Requires)
    external_dependencies: list[str] = Field(default_factory=list)
    failure_modes: list[str] = Field(default_factory=list)
    licence_class: str = "unknown"
    safety_critical: bool = False
    #: Why the maintainer admits this new technology while the admission lock
    #: stands (a named exception, with its primary capability and the duplicate
    #: check of _misfiled_implementation).
    lock_exception: str = Field(default="", max_length=500)

    @field_validator("code", "capability", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("technology", "parent", mode="before")
    @classmethod
    def _technology(cls, value):
        return _code(value) if value else None

    @field_validator("kind", mode="before")
    @classmethod
    def _kind(cls, value):
        if value in (None, ""):
            return None
        if value not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}")
        return value

    @field_validator("pathway")
    @classmethod
    def _pathway(cls, value):
        return _choice(value, PATHWAYS, "other")

    @field_validator("role")
    @classmethod
    def _role(cls, value):
        return _choice(value, ROLES, "candidate_implementation")

    @field_validator("validation", mode="before")
    @classmethod
    def _validation(cls, value):
        value = value if isinstance(value, dict) else {}
        return {k: {"answer": v} if isinstance(v, str) else v
                for k, v in value.items() if k in VALIDATION}

    @field_validator("comparison", mode="before")
    @classmethod
    def _comparison(cls, value):
        value = value if isinstance(value, dict) else {}
        return {k: str(v)[:300] for k, v in value.items() if k in COMPARISON and v is not None}

    @field_validator("requires", mode="before")
    @classmethod
    def _requires(cls, value):
        return value if isinstance(value, dict) else {}

    @field_validator("external_dependencies", "failure_modes", mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value)

    @field_validator("licence_class")
    @classmethod
    def _licence(cls, value):
        return _choice(value, LICENCE_CLASSES, "unknown")


class SecondaryIn(_Clipped):
    """``technology`` also directly provides ``capability``, beside the
    capability it is filed under (migration 038)."""
    technology: str
    capability: str
    note: str = Field(default="", max_length=1000)
    state: str = "INFERRED"
    source: str | None = None
    locator: str = Field(default="", max_length=300)

    @field_validator("technology", "capability", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)


#: Relation kinds that may name a route.
ROUTED = ("manufactured-with", "composed-of")


class RelationIn(_Clipped):
    """``technology`` is composed of, enabled by, an alternative to,
    manufactured with or maintained with ``related``, a technology.
    ``technology`` is a technology or, for every kind but alternative-to, a
    design (manufacturing dependencies, maintainer 2026-12-27). Manufactured-with
    edges sharing a ``route`` are one way to make it; routes are alternatives.
    A composed-of edge with a route is a part only on that route (a generator's
    engine is not in its tractor-driven form; maintainer 2026-12-28)."""
    technology: str
    related: str
    kind: str
    route: str = Field(default="", pattern=r"^[a-z0-9-]{0,40}$")
    note: str = Field(default="", max_length=1000)
    state: str = "INFERRED"
    source: str | None = None
    locator: str = Field(default="", max_length=300)

    @field_validator("technology", "related", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("kind")
    @classmethod
    def _kind(cls, value):
        if value not in RELATION_KINDS:
            raise ValueError(f"kind must be one of {RELATION_KINDS}")
        return value

    @model_validator(mode="after")
    def _route(self):
        if self.route and self.kind not in ROUTED:
            raise ValueError("only a manufactured-with or composed-of relation has a route")
        return self

    @field_validator("state", mode="before")
    @classmethod
    def _state(cls, value):
        return _state(value)


class DesignRevisionIn(_Clipped):
    """One revision of a design's engineering pack. The files stay in the AC
    repository; the row says which design the revision belongs to and the
    manifest it was registered with."""
    design: str
    pack: str = Field(pattern=r"^AC-BP-[A-Z0-9][A-Z0-9-]{0,39}$")
    revision: str = Field(pattern=r"^[A-Z]{1,3}$")
    manifest_path: str = Field(min_length=10, max_length=200)
    manifest_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    status: str = "draft"
    note: str = Field(default="", max_length=1000)

    @field_validator("design", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("status")
    @classmethod
    def _status(cls, value):
        if value not in REVISION_STATES:
            raise ValueError(f"status must be one of {REVISION_STATES}")
        return value


class AssessmentIn(_Clipped):
    subject_type: str = Field(pattern="^(need|capability|implementation)$")
    subject: str
    attribute: str = Field(pattern=r"^[a-z][a-z0-9_.-]{1,59}$")
    value: Any
    state: str = "INFERRED"
    source: str | None = None
    locator: str = Field(default="", max_length=300)
    excerpt: str = Field(default="", max_length=300)
    basis: str = Field(default="", max_length=1000)

    @field_validator("subject", mode="before")
    @classmethod
    def _code(cls, value):
        return _code(value)

    @field_validator("state", mode="before")
    @classmethod
    def _state(cls, value):
        return _state(value)


class GraphUpdate(_Clipped):
    origin: str = Field(pattern="^(applied-commons|maintainer|external-human)$")
    proposed_by: str = Field(min_length=3, max_length=200)
    job_id: int | None = None
    agent_run: str | None = Field(default=None, max_length=200)
    summary: str = Field(default="", max_length=2000)
    sources: list[SourceIn] = Field(default_factory=list, max_length=200)
    needs: list[NeedIn] = Field(default_factory=list, max_length=100)
    capabilities: list[CapabilityIn] = Field(default_factory=list, max_length=200)
    links: list[LinkIn] = Field(default_factory=list, max_length=500)
    dependencies: list[DependencyIn] = Field(default_factory=list, max_length=500)
    implementations: list[ImplementationIn] = Field(default_factory=list, max_length=300)
    relations: list[RelationIn] = Field(default_factory=list, max_length=500)
    secondary: list[SecondaryIn] = Field(default_factory=list, max_length=500)
    revisions: list[DesignRevisionIn] = Field(default_factory=list, max_length=100)
    assessments: list[AssessmentIn] = Field(default_factory=list, max_length=1000)


class GraphDecision(BaseModel):
    """The maintainer's decision on a need, capability or implementation
    (approved, rejected, or back to candidate), or on a link, dependency or
    technology relation (rejected, or approved to restore it). Safety-critical and medical
    records name the independent check behind the approval."""
    decision: str = Field(pattern="^(approved|rejected|candidate)$")
    note: str = Field(default="", max_length=2000)
    decided_by: str = Field(default="maintainer", min_length=3, max_length=200)
    independent_check: str | None = Field(default=None, max_length=500)


# ---------------------------------------------------------------------------
# Applying an update
# ---------------------------------------------------------------------------

class _Update:
    """Code-to-id lookups and the outcome counts for one update."""

    def __init__(self, cur, update_id: int, proposed_by: str, agent: bool = False):
        self.cur, self.id, self.by = cur, update_id, proposed_by
        #: An update from anyone but the maintainer is checked for misclassified
        #: records (semantic consolidation 2026-12-14, section 6).
        self.agent = agent
        self.counts: dict[str, int] = {}
        self.skipped: list[str] = []
        self.quarantined: list[str] = []
        self._ids: dict[tuple[str, str], dict | None] = {}

    def count(self, key: str) -> None:
        self.counts[key] = self.counts.get(key, 0) + 1

    def skip(self, why: str) -> None:
        self.skipped.append(why[:300])

    def hold(self, what: str) -> bool:
        """True when a structural change is held for the maintainer: it
        passed the checks, but only the maintainer changes the architecture."""
        if self.agent:
            self.quarantined.append(what[:300])
            self.count("quarantined")
        return self.agent

    def lookup(self, table: str, column: str, value: Any) -> dict | None:
        key = (table, str(value))
        if key not in self._ids:
            self.cur.execute(f"SELECT * FROM {table} WHERE {column} = %s", (value,))
            self._ids[key] = self.cur.fetchone()
        return self._ids[key]

    def forget(self, table: str, value: Any) -> None:
        self._ids.pop((table, str(value)), None)

    def category(self, name: str | None) -> dict | None:
        """A category of the existing taxonomy, by name (any case): the
        graph never adds a hierarchy of its own (section 2). A name the
        taxonomy directive of 2026-12-14 replaced stands for its successor;
        a retired category is never used."""
        key = ("need_categories", str(name).lower())
        if key not in self._ids:
            self.cur.execute("SELECT * FROM need_categories WHERE lower(name) = lower(%s) "
                             "AND track <> 'retired'",
                             (research.current_category(str(name)) or "",))
            self._ids[key] = self.cur.fetchone()
        return self._ids[key]

    def source(self, key: str | None) -> dict | None:
        """A source by key; an alias (a duplicate kept for its key) is
        read as the source it duplicates."""
        row = self.lookup("graph_sources", "key", key) if key else None
        alias = row and (row["bibliographic"] or {}).get("alias_of")
        return (self.lookup("graph_sources", "key", alias) or row) if alias else row

    def evidence(self, state: str, source_key: str | None, what: str) -> tuple[str, int | None]:
        """A SUPPORTED claim needs an independent source; without one it
        is kept as INFERRED (section 12: an inference never becomes fact)."""
        source = self.source(source_key)
        if source_key and source is None:
            self.skip(f"{what}: unknown source {source_key!r}, kept without it")
        if state == "SUPPORTED" and (source is None or source["origin"] != "external"):
            self.count("downgraded")
            state = "INFERRED"
        return state, source["id"] if source else None


def _upsert_node(up: _Update, table: str, code: str, fields: dict[str, Any]) -> int | None:
    """A candidate is replaced by a newer proposal; a decided record is
    kept as it is."""
    row = up.lookup(table, "code", code)
    if row is not None and row["status"] != "candidate":
        up.count(f"{table}_kept")
        return row["id"]
    columns = list(fields)
    if row is None:
        up.cur.execute(
            f"INSERT INTO {table} (code, proposed_by, update_id, {', '.join(columns)}) "
            f"VALUES (%s, %s, %s, {', '.join(['%s'] * len(columns))}) RETURNING id",
            (code, up.by, up.id, *fields.values()))
        up.count(f"{table}_created")
    else:
        sets = ", ".join(f"{c} = %s" for c in columns)
        up.cur.execute(
            f"UPDATE {table} SET {sets}, proposed_by = %s, update_id = %s, updated_at = NOW(), "
            f"revision = nextval('graph_revision') WHERE id = %s RETURNING id",
            (*fields.values(), up.by, up.id, row["id"]))
        up.count(f"{table}_updated")
    up.forget(table, code)
    return up.cur.fetchone()["id"]


def _edge(up: _Update, table: str, conflict: str, keys: tuple[str, ...],
          values: dict[str, Any]) -> None:
    """A claimed link or dependency; a newer claim replaces an active one
    and a rejected one stays rejected."""
    columns = list(values)
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in columns if c not in keys)
    up.cur.execute(
        f"INSERT INTO {table} ({', '.join(columns)}, update_id) "
        f"VALUES ({', '.join(['%s'] * len(columns))}, %s) "
        f"ON CONFLICT ({conflict}) DO UPDATE SET {updates}, update_id = EXCLUDED.update_id, "
        f"revision = nextval('graph_revision') WHERE {table}.status = 'active' "
        f"RETURNING (xmax = 0) AS inserted",
        (*values.values(), up.id))
    row = up.cur.fetchone()
    up.count(f"{table}_kept" if row is None else
             f"{table}_created" if row["inserted"] else f"{table}_updated")


def _range_value(attribute: str, value: Any) -> Any:
    if attribute in RANGES:
        prefix, top = RANGES[attribute]
        found = parse_range(value, prefix, top)
        return {"min": found[0], "max": found[1]} if found else None
    return value


def _plain(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _misfiled_capability(cur, code: str, name: str, agent: bool) -> str | None:
    """Why a capability is refused: it names buying or a product rather than
    a function, or it is the same function as a live capability; from an
    agent, also a technology or design Applied Commons already holds
    (semantic consolidation 2026-12-14). None when it may be stored."""
    if ACQUISITION.match(name):
        return ("names getting something, not a function: name what is done; buying is "
                "supply, recorded in external_dependencies")
    if re.search(r"[A-Z]", name[1:]):
        return "names a product, brand or place: name the function it provides"
    plain = _plain(name)
    if agent:
        cur.execute("SELECT code, name FROM implementations")
        for r in cur.fetchall():
            if r["code"] == code or (plain and _plain(r["name"]) == plain):
                return (f"is the technology or design {r['code']}; propose it as an "
                        "implementation of the capability it provides")
    cur.execute("SELECT code, name FROM capabilities WHERE code <> %s AND status <> 'rejected'",
                (code,))
    for r in cur.fetchall():
        if plain and _plain(r["name"]) == plain:
            return f"is the capability {r['code']} again; enrich that record instead"
    return None


#: Technology admission lock (maintainer 2026-12-27, Phase 2 development
#: instruction, section 3): while it stands, an autonomous update adds no
#: technology and does not rename one, move its primary capability or the
#: technology it specialises; the change is held for the maintainer, who may
#: admit a named exception. Descriptions, evidence, safety, designs and
#: decisions go on as before. The maintainer sets and lifts it as decisions; it
#: lapses LOCK_MONTHS after it was set (four months, or until lifted by hand).
LOCK, UNLOCK = "technology-lock", "technology-unlock"
LOCK_MONTHS = 4


def admission_lock(cur) -> dict | None:
    """The admission lock set last, standing now (live) or due to start, or
    None when it was lifted or has lapsed. Its decision's time is its start."""
    cur.execute("SELECT decision, rationale, author, created_at, "
                "created_at + make_interval(months => %s) AS until, "
                "created_at + make_interval(months => %s) > NOW() AS current, "
                "created_at <= NOW() AS started FROM decisions "
                "WHERE project_id IS NULL AND decision IN (%s, %s) ORDER BY id DESC LIMIT 1",
                (LOCK_MONTHS, LOCK_MONTHS, LOCK, UNLOCK))
    r = cur.fetchone()
    if r is None or r["decision"] != LOCK or not r["current"]:
        return None
    return {"since": r["created_at"], "until": r["until"], "live": r["started"],
            "by": r["author"], "reason": r["rationale"]}


def _misfiled_implementation(cur, code: str, name: str, capability_id: int) -> str | None:
    """Why an agent's implementation is refused: its code is a live
    capability's, or it repeats an implementation of the same capability."""
    cur.execute("SELECT 1 FROM capabilities WHERE code = %s AND status <> 'rejected'", (code,))
    if cur.fetchone():
        return "is a capability's code; an implementation needs a code of its own"
    plain = _plain(name)
    cur.execute("SELECT code, name FROM implementations WHERE capability_id = %s AND code <> %s "
                "AND status <> 'rejected'", (capability_id, code))
    for r in cur.fetchall():
        if plain and _plain(r["name"]) == plain:
            return f"is the implementation {r['code']} again; enrich that record instead"
    return None


def _ancestor(cur, start: int, goal: int) -> bool:
    """True when ``goal`` is ``start`` or a technology it specialises."""
    cur.execute("WITH RECURSIVE up(id) AS (SELECT %s::bigint UNION SELECT i.parent_id "
                "FROM implementations i JOIN up ON i.id = up.id WHERE i.parent_id IS NOT NULL) "
                "SELECT 1 FROM up WHERE id = %s", (start, goal))
    return cur.fetchone() is not None


def _composition_path(cur, start: int, goal: int) -> bool:
    """True when ``goal`` is ``start`` or something ``start`` is composed of."""
    cur.execute("WITH RECURSIVE down(id) AS (SELECT %s::bigint UNION SELECT r.related_id "
                "FROM technology_relations r JOIN down ON r.technology_id = down.id "
                "WHERE r.kind = 'composed-of' AND r.status = 'active') "
                "SELECT 1 FROM down WHERE id = %s", (start, goal))
    return cur.fetchone() is not None


def _kind_and_parents(up: _Update, i: ImplementationIn, existing: dict | None
                      ) -> tuple[str | None, dict | None, dict | None, str | None]:
    """(kind, technology, parent, why not). The kind is stated, or a record
    naming a technology is a design, or a stored record keeps its kind; it
    is never taken from a technology being absent. A decided record is kept
    as it is, so nothing is checked for it."""
    none = (None, None, None)
    if existing is not None and existing["status"] != "candidate":
        return existing["kind"], None, None, None
    kind = i.kind or ("design" if i.technology else None) or (existing or {}).get("kind")
    if kind is None:
        return (*none, "state its kind: 'technology', or 'design' or 'reference' with "
                       "the technology it realises or is about")
    if kind == "technology" and i.technology:
        return (*none, "a technology realises no technology; a specialised technology "
                       "names the one it specialises in 'parent'")
    if kind in REALISING and i.parent:
        return (*none, f"a {kind} specialises nothing; it names its technology")
    technology = parent = None
    if kind in REALISING:
        technology = up.lookup("implementations", "code", i.technology) if i.technology else None
        if (technology is None or technology["kind"] != "technology"
                or technology["status"] == "rejected" or i.technology == i.code):
            return (*none, f"a {kind} needs the live technology it realises or is about; "
                           f"{i.technology!r} is missing, rejected or not a technology")
    if i.parent:
        parent = up.lookup("implementations", "code", i.parent)
        if parent is None or parent["kind"] != "technology" or parent["status"] == "rejected":
            return (*none, f"parent {i.parent!r} is not a live technology")
        if existing is not None and _ancestor(up.cur, parent["id"], existing["id"]):
            return (*none, f"parent {i.parent!r} would close a cycle of specialisation")
    if existing is not None and existing["kind"] == "technology" and kind in REALISING:
        up.cur.execute("SELECT 1 FROM implementations WHERE technology_id = %s OR parent_id = %s",
                       (existing["id"], existing["id"]))
        if up.cur.fetchone():
            return (*none, "other records realise or specialise it, so it stays a technology")
    if kind == "technology":
        up.cur.execute("SELECT code FROM implementations WHERE kind = 'technology' "
                       "AND status <> 'rejected' AND lower(name) = lower(%s) AND code <> %s",
                       (i.name, i.code))
        same = up.cur.fetchone()
        if same:
            return (*none, f"is the technology {same['code']} again: one technology, one record")
    return kind, technology, parent, None


def apply_update(cur, item: GraphUpdate) -> dict[str, Any]:
    if item.job_id is not None:
        cur.execute("SELECT 1 FROM jobs WHERE id = %s", (item.job_id,))
        if cur.fetchone() is None:
            item.job_id = None
    cur.execute(
        "INSERT INTO graph_updates (origin, proposed_by, job_id, agent_run, summary, payload) "
        "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
        (item.origin, item.proposed_by, item.job_id, item.agent_run, item.summary,
         Jsonb(item.model_dump(mode="json"))))
    up = _Update(cur, cur.fetchone()["id"], item.proposed_by,
                 agent=item.origin != "maintainer")
    lock = admission_lock(cur) if item.implementations else None
    lock = lock if lock and lock["live"] else None

    for s in item.sources:
        row = s.row()
        cur.execute(
            f"INSERT INTO graph_sources ({', '.join(row)}, update_id) "
            f"VALUES ({', '.join(['%s'] * len(row))}, %s) ON CONFLICT (key) DO NOTHING "
            f"RETURNING id", (*row.values(), up.id))
        up.count("sources_created" if cur.fetchone() else "sources_known")

    for n in item.needs:
        category = up.category(n.category)
        if category is None:
            up.skip(f"need {n.code}: no category named {n.category!r}")
            continue
        if up.hold(f"need {n.code}" + (" and its map" if n.map is not None else "")):
            continue
        _upsert_node(up, "needs", n.code, {"category_id": category["id"], **n.fields()})

    for c in item.capabilities:
        clash = _misfiled_capability(cur, c.code, c.name, up.agent)
        if clash:
            up.skip(f"capability {c.code}: {clash}")
            continue
        if up.hold(f"capability {c.code}"):
            continue
        _upsert_node(up, "capabilities", c.code, c.fields())

    for link in item.links:
        capability = up.lookup("capabilities", "code", link.capability)
        need = up.lookup("needs", "code", link.need) if link.need else None
        category = up.category(link.category) if link.category else None
        what = f"link {link.capability} -> {link.need or link.category}"
        if capability is None:
            up.skip(f"{what}: no capability {link.capability!r}")
            continue
        if up.agent and capability["status"] == "rejected":
            up.skip(f"{what}: capability {link.capability} is retired")
            continue
        if link.need and need is None:
            up.skip(f"{what}: no need {link.need!r}")
            continue
        if need is not None and category is not None and category["id"] != need["category_id"]:
            up.skip(f"{what}: need {link.need} is not in {link.category}")
            continue
        if need is None and category is None:
            up.skip(f"{what}: no category named {link.category!r}")
            continue
        if up.hold(what):
            continue
        state, source_id = up.evidence(link.state, link.source, what)
        _edge(up, "capability_links", "capability_id, category_id, (COALESCE(need_id, 0))",
              ("capability_id", "category_id", "need_id"), {
            "capability_id": capability["id"],
            "category_id": need["category_id"] if need else category["id"],
            "need_id": need["id"] if need else None, "relevance": link.relevance,
            "note": link.note, "state": state, "source_id": source_id,
            "locator": link.locator})

    for d in item.dependencies:
        what = f"dependency {d.capability} -> {d.requires}"
        capability = up.lookup("capabilities", "code", d.capability)
        required = up.lookup("capabilities", "code", d.requires)
        if capability is None or required is None:
            up.skip(f"{what}: unknown capability")
            continue
        if up.agent and "rejected" in (capability["status"], required["status"]):
            up.skip(f"{what}: a retired capability")
            continue
        if capability["id"] == required["id"]:
            up.skip(f"{what}: a capability cannot require itself")
            continue
        if d.kind == "requires":
            loop = _requires_path(cur, required["id"], capability["id"])
            if loop:
                up.skip(f"{what}: would close a cycle of hard dependencies "
                        f"({' -> '.join([d.capability, *loop])}); make one edge "
                        "benefits-from or feedback")
                continue
        if up.hold(what):
            continue
        state, source_id = up.evidence(d.state, d.source, what)
        _edge(up, "capability_dependencies", "capability_id, requires_id",
              ("capability_id", "requires_id"), {
            "capability_id": capability["id"], "requires_id": required["id"],
            "kind": d.kind, "note": d.note, "state": state, "source_id": source_id,
            "locator": d.locator, "any_group": d.any_group, "condition": d.condition,
            "phase": d.phase})

    for i in item.implementations:
        capability = up.lookup("capabilities", "code", i.capability)
        if capability is None or capability["status"] == "rejected":
            up.skip(f"implementation {i.code}: no usable capability {i.capability!r}")
            continue
        clash = (_misfiled_implementation(cur, i.code, i.name, capability["id"])
                 if up.agent else None)
        if clash:
            up.skip(f"implementation {i.code}: {clash}")
            continue
        project_id = i.project_id
        if project_id is not None and up.lookup("projects", "id", project_id) is None:
            up.skip(f"implementation {i.code}: no project {project_id}, kept without it")
            project_id = None
        module = up.lookup("modules", "code", i.module) if i.module else None
        if i.module and module is None:
            up.skip(f"implementation {i.code}: no module {i.module!r}, kept without it")
        existing = up.lookup("implementations", "code", i.code)
        # An agent's new hardware or software design must name its technology
        # (section 2.5).
        project = up.lookup("projects", "id", project_id) if project_id is not None else None
        if (up.agent and existing is None and not i.technology and project is not None
                and project.get("form") in ("hardware", "software")):
            up.skip(f"implementation {i.code}: is a design (project {project_id}); name the "
                    "technology it realises")
            continue
        kind, technology, parent, why = _kind_and_parents(up, i, existing)
        # An agent never lowers a safety classification (maintainer
        # 2026-12-27): only the maintainer clears the flag.
        critical = i.safety_critical or bool(
            up.agent and existing is not None and existing["safety_critical"])
        if critical and not i.safety_critical and existing["status"] == "candidate":
            up.skip(f"implementation {i.code}: stays safety-critical; only the maintainer "
                    "clears the flag")
        if why:
            # Never stored as something else: a design whose technology is
            # unusable is not kept as a technology (migration 035).
            up.skip(f"implementation {i.code}: {why}; not stored")
            continue
        name, capability_id, parent_id = i.name, capability["id"], parent["id"] if parent else None
        if lock and kind == "technology" and up.agent and existing is None:
            up.quarantined.append(f"technology {i.code} ({i.name}): not added while the admission "
                                  f"lock stands (until {lock['until']:%Y-%m-%d})"[:300])
            up.count("held_by_lock")
            continue
        if lock and kind == "technology" and up.agent and existing["status"] == "candidate":
            moved = [f for f, old, new in (("name", existing["name"], name),
                                           ("primary capability", existing["capability_id"], capability_id),
                                           ("parent", existing["parent_id"], parent_id)) if old != new]
            if moved:
                up.quarantined.append(f"technology {i.code}: {', '.join(moved)} kept while the "
                                      "admission lock stands"[:300])
                up.count("held_by_lock")
                name, capability_id, parent_id = (existing["name"], existing["capability_id"],
                                                  existing["parent_id"])
        if lock and kind == "technology" and not up.agent and existing is None:
            clash = _misfiled_implementation(cur, i.code, i.name, capability["id"])
            if not i.lock_exception.strip() or clash:
                up.skip(f"technology {i.code}: a new technology while the admission lock stands is a "
                        "named exception: " + (clash or "give lock_exception, the reason"))
                continue
            up.count("lock_exceptions")
        validation = {}
        for key, answer in i.validation.items():
            state, source_id = up.evidence(answer.state, answer.source,
                                           f"implementation {i.code} {key}")
            validation[key] = {"answer": answer.answer, "state": state,
                               "source_id": source_id, "locator": answer.locator}
        boot = parse_range(i.bootstrap_level, "B", 7) or (None, None)
        claimed = parse_range(i.evidence_maturity, "E", 5) or (0, 0)
        _upsert_node(up, "implementations", i.code, {
            "capability_id": capability_id, "name": name, "description": i.description,
            "pathway": i.pathway, "role": i.role, "project_id": project_id,
            "module_id": module["id"] if module else None, "kind": kind,
            "technology_id": technology["id"] if technology else None,
            "parent_id": parent_id,
            "bootstrap_min": boot[0], "bootstrap_max": boot[1],
            "claimed_maturity_min": claimed[0], "claimed_maturity_max": claimed[1],
            "validation": Jsonb(validation), "comparison": Jsonb(i.comparison),
            "requires": Jsonb(i.requires.model_dump()),
            "external_dependencies": Jsonb(i.external_dependencies),
            "failure_modes": Jsonb(i.failure_modes), "licence_class": i.licence_class,
            "safety_critical": critical})

    for r in item.relations:
        what = f"relation {r.technology} {r.kind} {r.related}" + (f" (route {r.route})" if r.route else "")
        ends = [up.lookup("implementations", "code", c) for c in (r.technology, r.related)]
        bad = [c for n, (c, row) in enumerate(zip((r.technology, r.related), ends))
               if row is None or row["status"] == "rejected" or not (
                   row["kind"] == "technology"
                   or (n == 0 and row["kind"] == "design" and r.kind != "alternative-to"))]
        if bad:
            up.skip(f"{what}: {', '.join(bad)} is not a live technology"
                    + (" or design" if r.kind != "alternative-to" and bad == [r.technology] else ""))
            continue
        if ends[0]["id"] == ends[1]["id"]:
            up.skip(f"{what}: a technology cannot relate to itself")
            continue
        if r.kind == "composed-of" and _composition_path(cur, ends[1]["id"], ends[0]["id"]):
            up.skip(f"{what}: would close a cycle of composition")
            continue
        if up.hold(what):
            continue
        state, source_id = up.evidence(r.state, r.source, what)
        _edge(up, "technology_relations", "technology_id, related_id, kind, route",
              ("technology_id", "related_id", "kind", "route"), {
            "technology_id": ends[0]["id"], "related_id": ends[1]["id"], "kind": r.kind,
            "route": r.route, "note": r.note, "state": state, "source_id": source_id,
            "locator": r.locator})

    for s in item.secondary:
        what = f"secondary capability {s.technology} -> {s.capability}"
        tech = up.lookup("implementations", "code", s.technology)
        cap = up.lookup("capabilities", "code", s.capability)
        if tech is None or tech["kind"] != "technology" or tech["status"] == "rejected":
            up.skip(f"{what}: {s.technology} is not a live technology")
            continue
        if cap is None or cap["status"] == "rejected":
            up.skip(f"{what}: {s.capability} is not a live capability")
            continue
        if cap["id"] == tech["capability_id"]:
            up.skip(f"{what}: it is the capability the technology is filed under")
            continue
        if up.hold(what):
            continue
        state, source_id = up.evidence(s.state, s.source, what)
        _edge(up, "technology_capabilities", "technology_id, capability_id",
              ("technology_id", "capability_id"), {
            "technology_id": tech["id"], "capability_id": cap["id"],
            "note": s.note, "state": state, "source_id": source_id, "locator": s.locator})

    for v in item.revisions:
        what = f"pack {v.pack} revision {v.revision}"
        design = up.lookup("implementations", "code", v.design)
        if design is None or design["kind"] != "design" or design["status"] == "rejected":
            up.skip(f"{what}: {v.design!r} is not a live engineering design")
            continue
        cur.execute("SELECT 1 FROM design_revisions WHERE pack_id = %s AND design_id <> %s",
                    (v.pack, design["id"]))
        if cur.fetchone():
            up.skip(f"{what}: the pack belongs to another design")
            continue
        cur.execute("SELECT status, manifest_sha256 FROM design_revisions "
                    "WHERE pack_id = %s AND revision = %s", (v.pack, v.revision))
        known = cur.fetchone()
        if known and known["status"] == "released" and known["manifest_sha256"] != v.manifest_sha256:
            up.skip(f"{what}: released, so its manifest is fixed; publish a new revision")
            continue
        if up.hold(what):
            continue
        cur.execute(
            "INSERT INTO design_revisions (design_id, pack_id, revision, manifest_path, "
            "manifest_sha256, status, note, update_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
            "ON CONFLICT (pack_id, revision) DO UPDATE SET design_id = EXCLUDED.design_id, "
            "manifest_path = EXCLUDED.manifest_path, manifest_sha256 = EXCLUDED.manifest_sha256, "
            "status = EXCLUDED.status, note = EXCLUDED.note, update_id = EXCLUDED.update_id, "
            "updated_at = NOW(), revision_seq = nextval('graph_revision') "
            "RETURNING (xmax = 0) AS inserted",
            (design["id"], v.pack, v.revision, v.manifest_path, v.manifest_sha256, v.status,
             v.note, up.id))
        up.count("design_revisions_created" if cur.fetchone()["inserted"]
                 else "design_revisions_updated")

    tables = {v: k for k, v in NODES.items()}
    for a in item.assessments:
        what = f"assessment {a.subject_type} {a.subject} {a.attribute}"
        subject = up.lookup(tables[a.subject_type], "code", a.subject)
        if subject is None:
            up.skip(f"{what}: no such {a.subject_type}")
            continue
        if up.agent and subject.get("status") == "rejected":
            up.skip(f"{what}: a rejected or retired record")
            continue
        value = _range_value(a.attribute, a.value)
        if a.attribute in RISK_ATTRIBUTES:
            level = risk_level(a.value, RISK_ATTRIBUTES[a.attribute])
            value = None if level is None else f"{RISK_ATTRIBUTES[a.attribute]}{level}"
        if value is None:
            up.skip(f"{what}: unreadable value {a.value!r}")
            continue
        state, source_id = up.evidence(a.state, a.source, what)
        cur.execute(
            "SELECT 1 FROM graph_assessments WHERE subject_type = %s AND subject_id = %s "
            "AND attribute = %s AND value = %s AND state = %s AND source_id IS NOT DISTINCT "
            "FROM %s AND assessor = %s",
            (a.subject_type, subject["id"], a.attribute, Jsonb(value), state, source_id,
             item.proposed_by))
        if cur.fetchone():
            up.count("assessments_known")
            continue
        cur.execute(
            "INSERT INTO graph_assessments (subject_type, subject_id, attribute, value, state, "
            "source_id, locator, excerpt, basis, assessor, update_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (a.subject_type, subject["id"], a.attribute, Jsonb(value), state, source_id,
             a.locator, a.excerpt, a.basis, item.proposed_by, up.id))
        up.count("assessments_created")

    # Maps last: their nodes and rules refer to capabilities this update may
    # have created. A decided need keeps its map, as it keeps its text; an
    # agent's map is checked, then held with its need.
    with_map = [n for n in item.needs if n.map is not None]
    if with_map:
        cur.execute("SELECT code FROM capabilities WHERE status <> 'rejected'")
        known = {r["code"] for r in cur.fetchall()}
        cur.execute("SELECT lower(name) AS name FROM need_categories WHERE track <> 'retired'")
        categories = {r["name"] for r in cur.fetchall()}
        cur.execute("SELECT key FROM graph_sources")
        source_keys = {r["key"] for r in cur.fetchall()}
        for n in with_map:
            row = up.lookup("needs", "code", n.code)
            if row is None and not up.agent:
                continue
            if row is not None and row["status"] != "candidate":
                up.count("maps_kept")
                continue
            stored, problems = check_map(n.map, known, categories, source_keys)
            if stored is None:
                for p in problems:
                    up.skip(f"map {n.code}: {p}")
                continue
            if up.agent:
                continue
            cur.execute("UPDATE needs SET map = %s, updated_at = NOW(), "
                        "revision = nextval('graph_revision') WHERE id = %s",
                        (Jsonb(stored), row["id"]))
            up.count("maps_stored")

    cur.execute("UPDATE graph_updates SET counts = %s WHERE id = %s",
                (Jsonb({**up.counts, "skipped": len(up.skipped)}), up.id))
    return {"update_id": up.id, "counts": up.counts, "skipped": up.skipped,
            "quarantined": up.quarantined}


def _requires_path(cur, start: int, goal: int) -> list[str] | None:
    """The codes along a path of active hard dependencies from ``start``
    to ``goal``, or None."""
    cur.execute(
        """
        WITH RECURSIVE walk(id, path) AS (
            SELECT %s::bigint, ARRAY[%s::bigint]
            UNION ALL
            SELECT d.requires_id, w.path || d.requires_id
            FROM capability_dependencies d JOIN walk w ON d.capability_id = w.id
            WHERE d.kind = 'requires' AND d.status = 'active'
              AND NOT d.requires_id = ANY(w.path)
        )
        SELECT path FROM walk WHERE id = %s LIMIT 1
        """, (start, start, goal))
    row = cur.fetchone()
    if row is None:
        return None
    cur.execute("SELECT id, code FROM capabilities WHERE id = ANY(%s)", (row["path"],))
    codes = {r["id"]: r["code"] for r in cur.fetchall()}
    return [codes[i] for i in row["path"]]


# ---------------------------------------------------------------------------
# Decisions
# ---------------------------------------------------------------------------

def _medical(cur, table: str, row: dict) -> bool:
    if table == "needs":
        cur.execute("SELECT name FROM need_categories WHERE id = %s", (row["category_id"],))
        return cur.fetchone()["name"] in MEDICAL
    capability_id = row["id"] if table == "capabilities" else row["capability_id"]
    cur.execute("SELECT 1 FROM capability_links l JOIN need_categories c ON c.id = l.category_id "
                "WHERE l.capability_id = %s AND l.status = 'active' AND c.name = ANY(%s)",
                (capability_id, list(MEDICAL)))
    return cur.fetchone() is not None


def decide(cur, kind: str, item_id: int, item: GraphDecision) -> tuple[int, dict]:
    """(HTTP status, body) for a decision on a record of ``kind``."""
    if kind in EDGES:
        status = "rejected" if item.decision == "rejected" else "active"
        cur.execute(f"UPDATE {EDGE_TABLES[kind]} SET status = %s, "
                    f"revision = nextval('graph_revision') WHERE id = %s RETURNING id, status",
                    (status, item_id))
        row = cur.fetchone()
        return (200, row) if row else (404, {"detail": "not found"})
    if kind not in NODES:
        return 404, {"detail": "not found"}
    cur.execute(f"SELECT * FROM {kind} WHERE id = %s FOR UPDATE", (item_id,))
    row = cur.fetchone()
    if row is None:
        return 404, {"detail": "not found"}
    check = (item.independent_check or "").strip()
    if item.decision == "approved":
        if kind == "capabilities":
            cur.execute("SELECT 1 FROM capability_links WHERE capability_id = %s "
                        "AND status = 'active'", (item_id,))
            if cur.fetchone() is None:
                return 409, {"detail": "link it to the needs it serves first"}
        if kind == "implementations":
            cur.execute("SELECT status FROM capabilities WHERE id = %s", (row["capability_id"],))
            if cur.fetchone()["status"] != "approved":
                return 409, {"detail": "approve its capability first"}
        if (row.get("safety_critical") or _medical(cur, kind, row)) and not check:
            # The independent check is the graph-review of this revision,
            # unless the maintainer names another one.
            review = latest_review(cur, NODES[kind], item_id, row["revision"])
            if review is None:
                return 409, {"detail": "safety-critical or medical: waiting for its independent "
                                       "review (graph-review), or name the independent check"}
            if review["recommendation"] != "approve":
                return 409, {"detail": f"its independent review recommends "
                                       f"{review['recommendation']}: revise it, or name an "
                                       f"independent check to approve anyway"}
            check = (f"graph-review {review['id']} (job {review['job_id']}, "
                     f"{review['reviewer']}): approve")
    cur.execute(
        f"UPDATE {kind} SET status = %s, decision_note = %s, decided_by = %s, "
        f"independent_check = %s, decided_at = NOW(), revision = nextval('graph_revision') "
        f"WHERE id = %s RETURNING id, code, status, independent_check",
        (item.decision, item.note or None, item.decided_by, check or None, item_id))
    return 200, cur.fetchone()


# ---------------------------------------------------------------------------
# Reading the graph
# ---------------------------------------------------------------------------

def _maturity(row: dict, supported: int | None) -> dict[str, Any]:
    """Claimed and supported evidence maturity; the level is what
    independent sourced evidence supports, E0 without any. A claim is kept
    as provenance and marked unverified where no assessment supports it, or
    as exceeding its support; only the level counts anywhere. Its subject is
    the record itself (section 7): for a technology, how established the
    technology is; for a design, the evidence for that design only, which
    never lowers or raises its technology's."""
    high = row["claimed_maturity_max"]
    state = ("unverified" if supported is None
             else "claim exceeds support" if high is not None and high > supported
             else "supported")
    return {"subject": row.get("kind") or "unknown",
            "claimed": show_range(row["claimed_maturity_min"], high, "E"),
            "supported": None if supported is None else f"E{supported}",
            "state": state,
            "level": supported or 0,
            "meaning": MATURITY[supported or 0]}


def _supported(cur, ids: list[int]) -> dict[int, int]:
    """The highest evidence maturity each implementation's SUPPORTED
    assessments from independent sources establish (the lower end of a
    claimed range counts)."""
    if not ids:
        return {}
    cur.execute(
        "SELECT a.subject_id, max((a.value->>'min')::int) AS level "
        "FROM graph_assessments a JOIN graph_sources s ON s.id = a.source_id "
        "WHERE a.subject_type = 'implementation' AND a.subject_id = ANY(%s) "
        "AND a.attribute = 'evidence_maturity' AND a.state = 'SUPPORTED' "
        "AND s.origin = 'external' GROUP BY a.subject_id", (ids,))
    return {r["subject_id"]: r["level"] for r in cur.fetchall()}


def _assessments(cur, subject_type: str, subject_id: int) -> list[dict]:
    """A record's assessments, with each attribute marked conflicted when
    the claims about it disagree (section 33: disagreement is kept)."""
    cur.execute(
        "SELECT a.id, a.attribute, a.value, a.state, a.locator, a.excerpt, a.basis, a.assessor, "
        "a.created_at, s.key AS source, s.title AS source_title, s.origin AS source_origin "
        "FROM graph_assessments a LEFT JOIN graph_sources s ON s.id = a.source_id "
        "WHERE a.subject_type = %s AND a.subject_id = %s ORDER BY a.attribute, a.id",
        (subject_type, subject_id))
    rows = cur.fetchall()
    values: dict[str, set] = {}
    for r in rows:
        if r["state"] in ("SUPPORTED", "INFERRED"):
            values.setdefault(r["attribute"], set()).add(repr(r["value"]))
        elif r["state"] == "CONFLICTED":
            values.setdefault(r["attribute"], set()).update({"a", "b"})
    for r in rows:
        r["conflicted"] = len(values.get(r["attribute"], ())) > 1
    return rows


def _technologies(cur, rows: list[dict]) -> list[dict]:
    """Give each implementation row the code of the technology it realises
    and of the technology it specialises, and its primary capability: a
    technology's own, a design's technology's (migration 035). A design's
    own capability is the one it is applied to."""
    ids = sorted({r[k] for r in rows for k in ("technology_id", "parent_id") if r.get(k)})
    found = {}
    if ids:
        cur.execute("SELECT i.id, i.code, c.code AS capability FROM implementations i "
                    "JOIN capabilities c ON c.id = i.capability_id WHERE i.id = ANY(%s)", (ids,))
        found = {r["id"]: r for r in cur.fetchall()}
    for r in rows:
        tech = found.get(r.get("technology_id"))
        r["technology"] = tech["code"] if tech else None
        r["technology_capability"] = tech["capability"] if tech else None
        r["parent"] = found[r["parent_id"]]["code"] if r.get("parent_id") in found else None
    return rows


def _implementation(row: dict, supported: dict[int, int]) -> dict[str, Any]:
    return {
        "id": row["id"], "code": row["code"], "name": row["name"], "status": row["status"],
        "pathway": row["pathway"], "role": row["role"], "description": row["description"],
        "bootstrap": show_range(row["bootstrap_min"], row["bootstrap_max"], "B"),
        "bootstrap_min": row["bootstrap_min"], "bootstrap_max": row["bootstrap_max"],
        "evidence_maturity": _maturity(row, supported.get(row["id"])),
        "project_id": row["project_id"], "module_id": row["module_id"],
        "kind": row.get("kind"),
        "technology_id": row.get("technology_id"), "technology": row.get("technology"),
        "parent_id": row.get("parent_id"), "parent": row.get("parent"),
        "licence_class": row["licence_class"], "safety_critical": row["safety_critical"],
        "validation": {k: row["validation"].get(k, {"answer": "", "state": "UNKNOWN"})
                       for k in VALIDATION},
        "comparison": row["comparison"], "requires": row["requires"],
        "external_dependencies": row["external_dependencies"],
        "failure_modes": row["failure_modes"], "revision": row["revision"],
        **_decision(row),
    }


def _decision(row: dict) -> dict[str, Any]:
    """The last decision on a record, so a later one can carry it forward
    (approval history, semantic consolidation 2026-12-14)."""
    return {k: row.get(k) for k in ("decided_by", "decided_at", "decision_note",
                                    "independent_check")}


def _risks(cur) -> dict[tuple[str, int], dict[str, Any]]:
    """Each record's risk rating: the maintainer's latest severity and
    likelihood (a reviewer's or a worker's rating is an assessment like any
    other and does not set it), with the class the matrix gives."""
    cur.execute(
        "SELECT DISTINCT ON (a.subject_type, a.subject_id, a.attribute) a.subject_type, "
        "a.subject_id, a.attribute, a.value, a.basis, a.assessor, a.created_at "
        "FROM graph_assessments a JOIN graph_updates u ON u.id = a.update_id "
        "WHERE a.attribute = ANY(%s) AND u.origin = 'maintainer' "
        "ORDER BY a.subject_type, a.subject_id, a.attribute, a.id DESC", (list(RISK_ATTRIBUTES),))
    found: dict[tuple[str, int], dict[str, Any]] = {}
    for r in cur.fetchall():
        level = risk_level(r["value"], RISK_ATTRIBUTES[r["attribute"]])
        if level is not None:
            found.setdefault((r["subject_type"], r["subject_id"]), {})[r["attribute"]] = (level, r)
    out = {}
    for key, parts in found.items():
        if len(parts) < 2:
            continue
        (severity, s), (likelihood, l) = parts["risk.severity"], parts["risk.likelihood"]
        out[key] = {"severity": severity, "likelihood": likelihood,
                    "class": risk_class(severity, likelihood),
                    "basis": " ".join(x for x in dict.fromkeys((s["basis"], l["basis"])) if x),
                    "assessed_by": l["assessor"], "assessed_at": max(s["created_at"], l["created_at"])}
    return out


def _capability(row: dict) -> dict[str, Any]:
    out = {k: row[k] for k in ("id", "code", "name", "status", "description", "purpose",
                               "requires", "produces", "external_dependencies",
                               "self_reproduction_fraction", "resilience", "failure_modes",
                               "confidence", "uncertainties", "safety_critical", "revision")}
    out["bootstrap"] = show_range(row["bootstrap_min"], row["bootstrap_max"], "B")
    out["routes"] = row.get("routes") or []
    out.update(_decision(row))
    return out


def _links(cur, where: str, params: tuple) -> list[dict]:
    cur.execute(
        "SELECT l.id, l.capability_id, cap.code AS capability, cap.name AS capability_name, "
        "cap.status AS capability_status, l.category_id, c.name AS category, c.layer, c.track, "
        "l.need_id, n.code AS need, n.name AS need_name, l.relevance, l.note, l.state, "
        "l.locator, s.key AS source, l.status "
        "FROM capability_links l JOIN capabilities cap ON cap.id = l.capability_id "
        "JOIN need_categories c ON c.id = l.category_id "
        "LEFT JOIN needs n ON n.id = l.need_id LEFT JOIN graph_sources s ON s.id = l.source_id "
        f"WHERE {where} ORDER BY c.layer NULLS LAST, c.name, n.code NULLS FIRST, cap.code",
        params)
    return cur.fetchall()


def _dependencies(cur, where: str, params: tuple) -> list[dict]:
    cur.execute(
        "SELECT d.id, a.code AS capability, a.name AS capability_name, b.code AS requires, "
        "b.name AS requires_name, d.kind, d.note, d.state, d.locator, s.key AS source, d.status, "
        "d.any_group, d.condition, d.phase "
        "FROM capability_dependencies d JOIN capabilities a ON a.id = d.capability_id "
        "JOIN capabilities b ON b.id = d.requires_id "
        "LEFT JOIN graph_sources s ON s.id = d.source_id "
        f"WHERE {where} ORDER BY a.code, b.code", params)
    return cur.fetchall()


def list_needs(cur) -> list[dict]:
    cur.execute(
        "SELECT n.id, n.code, n.name, n.status, n.baseline_status, c.id AS category_id, "
        "c.name AS category, c.layer, n.revision, "
        "(SELECT count(*) FROM capability_links l WHERE l.status = 'active' AND "
        " (l.need_id = n.id OR (l.need_id IS NULL AND l.category_id = n.category_id))) "
        " AS capabilities "
        "FROM needs n JOIN need_categories c ON c.id = n.category_id "
        "ORDER BY c.layer NULLS LAST, c.name, n.code")
    return cur.fetchall()


def need_detail(cur, need_id: int, max_bootstrap: int | None = None) -> dict | None:
    """Layer, category, need, the capabilities it requires, their
    implementations with bootstrap level and supported evidence maturity,
    and the gaps the records show (section 37's chain). Capabilities linked
    to the whole category count for each of its needs. ``max_bootstrap``
    limits the implementations that count to those buildable at that level
    (section 38: B1-B2)."""
    cur.execute("SELECT n.*, c.name AS category, c.layer, c.track FROM needs n "
                "JOIN need_categories c ON c.id = n.category_id WHERE n.id = %s", (need_id,))
    need = cur.fetchone()
    if need is None:
        return None
    links = _links(cur, "l.status = 'active' AND (l.need_id = %s OR "
                        "(l.need_id IS NULL AND l.category_id = %s))",
                   (need_id, need["category_id"]))
    cap_ids = sorted({l["capability_id"] for l in links})
    cur.execute("SELECT * FROM implementations WHERE capability_id = ANY(%s) "
                "AND status <> 'rejected' ORDER BY capability_id, code", (cap_ids,))
    impls = _technologies(cur, cur.fetchall())
    supported = _supported(cur, [i["id"] for i in impls])
    capabilities, gaps = [], []
    for link in links:
        mine = [_implementation(i, supported) for i in impls
                if i["capability_id"] == link["capability_id"]]
        usable = [i for i in mine if i["status"] == "approved"
                  and (max_bootstrap is None or (i["bootstrap_min"] is not None
                                                 and i["bootstrap_min"] <= max_bootstrap))]
        best = max((i["evidence_maturity"]["level"] for i in usable), default=None)
        capabilities.append({**link, "scope": "need" if link["need_id"] else "category",
                             "implementations": mine,
                             "best_supported_maturity": None if best is None else f"E{best}"})
        if link["relevance"] == "required" and (best is None or best < 3):
            gaps.append({
                "capability": link["capability"], "capability_name": link["capability_name"],
                "kind": "no approved implementation" if best is None
                        else f"best supported evidence E{best}, below field deployed (E3)",
                "within_bootstrap": None if max_bootstrap is None else f"B{max_bootstrap}"})
    return {"need": need, "capabilities": capabilities, "gaps": gaps,
            "assessments": _assessments(cur, "need", need_id),
            "review": latest_review(cur, "need", need_id),
            "note": "Gaps are derived from approved records and sourced evidence only; "
                    "the baseline status is a separate judgement."}


def list_capabilities(cur) -> list[dict]:
    cur.execute(
        "SELECT cap.id, cap.code, cap.name, cap.status, cap.bootstrap_min, cap.bootstrap_max, "
        "cap.safety_critical, cap.revision, "
        "(SELECT coalesce(jsonb_agg(DISTINCT c.name), '[]'::jsonb) FROM capability_links l "
        " JOIN need_categories c ON c.id = l.category_id "
        " WHERE l.capability_id = cap.id AND l.status = 'active') AS serves, "
        "(SELECT count(*) FROM implementations i WHERE i.capability_id = cap.id "
        " AND i.status <> 'rejected') AS implementations "
        "FROM capabilities cap ORDER BY cap.code")
    rows = cur.fetchall()
    for r in rows:
        r["bootstrap"] = show_range(r.pop("bootstrap_min"), r.pop("bootstrap_max"), "B")
    return rows


def capability_detail(cur, capability_id: int) -> dict | None:
    """A capability with what it serves (navigation by capability, section
    29), what it requires and what requires it, its implementations and
    the assessments about it."""
    cur.execute("SELECT * FROM capabilities WHERE id = %s", (capability_id,))
    row = cur.fetchone()
    if row is None:
        return None
    cur.execute("SELECT * FROM implementations WHERE capability_id = %s ORDER BY code",
                (capability_id,))
    impls = _technologies(cur, cur.fetchall())
    supported = _supported(cur, [i["id"] for i in impls])
    implementations = []
    for i in impls:
        out = _implementation(i, supported)
        out["assessments"] = _assessments(cur, "implementation", i["id"])
        out["review"] = latest_review(cur, "implementation", i["id"])
        implementations.append(out)
    return {
        "capability": _capability(row),
        "serves": _links(cur, "l.capability_id = %s", (capability_id,)),
        "requires": _dependencies(cur, "d.capability_id = %s", (capability_id,)),
        "required_by": _dependencies(cur, "d.requires_id = %s", (capability_id,)),
        "implementations": implementations,
        "assessments": _assessments(cur, "capability", capability_id),
        "review": latest_review(cur, "capability", capability_id),
    }


def export(cur, include_candidates: bool = False) -> dict[str, Any]:
    """The graph as one self-describing document, readable without Applied
    Commons or a model (section 35): the scales, the taxonomy, the records,
    their claims and the sources they cite (metadata only, never content)."""
    wanted = ("approved", "candidate") if include_candidates else ("approved",)
    cur.execute("SELECT last_value, is_called FROM graph_revision")
    seq = cur.fetchone()
    cur.execute("SELECT id, layer, name, scope, track FROM need_categories ORDER BY layer "
                "NULLS LAST, name")
    categories = cur.fetchall()
    cur.execute("SELECT * FROM needs WHERE status = ANY(%s) ORDER BY code", (list(wanted),))
    needs = cur.fetchall()
    cur.execute("SELECT * FROM capabilities WHERE status = ANY(%s) ORDER BY code",
                (list(wanted),))
    caps = cur.fetchall()
    cap_ids = [c["id"] for c in caps]
    need_ids = [n["id"] for n in needs]
    cur.execute("SELECT * FROM implementations WHERE status = ANY(%s) AND capability_id = ANY(%s) "
                "ORDER BY code", (list(wanted), cap_ids))
    impls = _technologies(cur, cur.fetchall())
    supported = _supported(cur, [i["id"] for i in impls])
    links = [l for l in _links(cur, "l.status = 'active' AND l.capability_id = ANY(%s)",
                               (cap_ids,))
             if l["need_id"] is None or l["need_id"] in need_ids]
    # A map or an exported capability may refer to a capability not in this
    # export (a candidate, when only approved records are exported): it is
    # listed as pending, never dropped; a reference to a rejected or missing
    # capability is a problem. An edge between two nodes of one exported map
    # is kept, so the map can be drawn whole.
    within = [[node.get("capability") for node in (n.get("map") or {}).get("nodes") or []]
              for n in needs]
    deps = _dependencies(cur, "d.status = 'active' AND (d.capability_id = ANY(%s) "
                              "OR d.requires_id = ANY(%s) OR EXISTS (SELECT 1 FROM "
                              "jsonb_array_elements(%s::jsonb) m(codes) WHERE m.codes ? a.code "
                              "AND m.codes ? b.code))",
                         (cap_ids, cap_ids, Jsonb(within)))
    exported = {c["code"] for c in caps}
    referenced = {d["capability"] for d in deps} | {d["requires"] for d in deps}
    problems: list[str] = []
    for n in needs:
        m = n.get("map") or {}
        for node in m.get("nodes") or []:
            referenced.add(node.get("capability"))
        for r in m.get("rules") or []:
            try:
                referenced.update(rule_refs(r.get("expr")))
            except ValueError as exc:
                problems.append(f"map {n['code']}: rule {r.get('level')}: {exc}")
    referenced.discard(None)
    cur.execute("SELECT code, name, status FROM capabilities WHERE code = ANY(%s)",
                (sorted(referenced - exported),))
    pending = [r for r in cur.fetchall() if r["status"] != "rejected"]
    missing = referenced - exported - {p["code"] for p in pending}
    problems += [f"reference to a rejected or missing capability {c!r}" for c in sorted(missing)]
    deps = [d for d in deps if d["capability"] not in missing and d["requires"] not in missing]
    loop = requires_cycle([(d["capability"], d["requires"]) for d in deps
                           if d["kind"] == "requires"])
    if loop:
        problems.append("cycle of hard dependencies: " + " -> ".join(loop))
    cur.execute(
        "SELECT a.subject_type, a.subject_id, a.attribute, a.value, a.state, a.locator, "
        "a.excerpt, a.basis, a.assessor, s.key AS source FROM graph_assessments a "
        "LEFT JOIN graph_sources s ON s.id = a.source_id WHERE "
        "(a.subject_type = 'need' AND a.subject_id = ANY(%s)) OR "
        "(a.subject_type = 'capability' AND a.subject_id = ANY(%s)) OR "
        "(a.subject_type = 'implementation' AND a.subject_id = ANY(%s)) ORDER BY a.id",
        (need_ids, cap_ids, [i["id"] for i in impls]))
    assessments = cur.fetchall()
    cur.execute("SELECT key, family, source_type, title, uri, revision, bibliographic, "
                "source_quality, source_authority, origin, license_original, license_verified, "
                "attribution, derivative_status, redistribution_allowed FROM graph_sources "
                "ORDER BY key")
    sources = cur.fetchall()
    codes = {"need": {n["id"]: n["code"] for n in needs},
             "capability": {c["id"]: c["code"] for c in caps},
             "implementation": {i["id"]: i["code"] for i in impls}}
    for a in assessments:
        a["subject"] = codes[a.pop("subject_type")].get(a.pop("subject_id"))
    cap_code = codes["capability"]
    # Capabilities retired into others (semantic consolidation 2026-12-14):
    # their addresses stay, saying where the content went.
    cur.execute("SELECT code, name, decided_at, decision_note FROM capabilities "
                "WHERE status = 'rejected' AND decision_note LIKE 'Superseded%%' ORDER BY code")
    retired = cur.fetchall()
    impl_ids = [i["id"] for i in impls]
    cur.execute("SELECT r.id, a.code AS technology, b.code AS related, r.kind, r.route, r.note, "
                "r.state, s.key AS source, r.locator FROM technology_relations r "
                "JOIN implementations a ON a.id = r.technology_id "
                "JOIN implementations b ON b.id = r.related_id "
                "LEFT JOIN graph_sources s ON s.id = r.source_id "
                "WHERE r.status = 'active' AND r.technology_id = ANY(%s) AND r.related_id = ANY(%s) "
                "ORDER BY a.code, r.kind, b.code", (impl_ids, impl_ids))
    relations = cur.fetchall()
    risks = _risks(cur)
    # Capabilities a technology provides beside the one it is filed under; one
    # that became its own capability since is not repeated.
    cur.execute("SELECT t.id, a.code AS technology, c.code AS capability, t.note, t.state, "
                "s.key AS source, t.locator FROM technology_capabilities t "
                "JOIN implementations a ON a.id = t.technology_id "
                "JOIN capabilities c ON c.id = t.capability_id "
                "LEFT JOIN graph_sources s ON s.id = t.source_id "
                "WHERE t.status = 'active' AND t.technology_id = ANY(%s) AND t.capability_id = ANY(%s) "
                "AND t.capability_id <> a.capability_id AND a.kind = 'technology' "
                "ORDER BY a.code, c.code", (impl_ids, list(cap_code)))
    secondary = cur.fetchall()
    cur.execute("SELECT d.code AS design, r.pack_id AS pack, r.revision, r.manifest_path, "
                "r.manifest_sha256, r.status, r.note FROM design_revisions r "
                "JOIN implementations d ON d.id = r.design_id WHERE r.design_id = ANY(%s) "
                "ORDER BY r.pack_id, r.revision", (impl_ids,))
    design_revisions = cur.fetchall()
    return {
        "format": "applied-commons capability graph 1",
        "graph_revision": seq["last_value"] if seq["is_called"] else 0,
        "includes": list(wanted),
        "scales": {"bootstrap": {f"B{k}": v for k, v in BOOTSTRAP.items()},
                   "risk": {"severity": {f"S{k}": v for k, v in RISK_SEVERITY.items()},
                            "likelihood": {f"L{k}": v for k, v in RISK_LIKELIHOOD.items()},
                            "classes": RISK_CLASSES,
                            "rule": "severity times likelihood: 1-3 low, 4-6 medium, 8-16 high"},
                   "value_states": list(VALUE_STATES), "acceptance_states": list(acceptance.STATES),
                   "approvals": list(acceptance.APPROVALS), "dependency_phases": list(DEPENDENCY_PHASES[1:]),
                   "evidence_maturity": {f"E{k}": v for k, v in MATURITY.items()},
                   "evidence_states": list(STATES), "validation_questions": VALIDATION},
        "categories": categories,
        "needs": [{**{k: n[k] for k in ("code", "name", "desired_state", "minimum_threshold",
                                        "baseline_threshold", "improved_threshold",
                                        "improvements", "baseline_status", "baseline_note",
                                        "status", "map")},
                   **_decision(n),
                   "category_id": n["category_id"],
                   # Acceptance state of each level as the records stand: with no
                   # observation records yet, incomplete or defined (acceptance.py).
                   "acceptance": ({lv: acceptance.level_state((n["map"].get("thresholds") or {}).get(lv))
                                   for lv in MAP_LEVELS} if n.get("map") else {})}
                  for n in needs],
        "capabilities": [{**_capability(c), "risk": risks.get(("capability", c["id"]))}
                         for c in caps],
        "pending": pending,
        "retired": retired,
        "problems": problems,
        "links": [{k: l[k] for k in ("capability", "category", "need", "relevance", "note",
                                     "state", "source", "locator")} for l in links],
        "dependencies": [{k: d[k] for k in ("capability", "requires", "kind", "note", "state",
                                            "source", "locator", "any_group", "condition",
                                            "phase")}
                         for d in deps],
        # A technology's capability is its primary one; a design is applied
        # to its own capability and owned by its technology's.
        "implementations": [{**_implementation(i, supported),
                             "risk": risks.get(("implementation", i["id"])),
                             "capability": cap_code[i["capability_id"]],
                             "primary_capability": (i["technology_capability"]
                                                    if i["kind"] in REALISING
                                                    else cap_code[i["capability_id"]])}
                            for i in impls],
        "relations": relations,
        "secondary": secondary,
        "design_revisions": design_revisions,
        "assessments": assessments,
        "sources": sources,
    }


# ---------------------------------------------------------------------------
# Independent review of safety-critical and medical candidates
# ---------------------------------------------------------------------------

REVIEW = "graph-review"
REVIEW_PRIORITY = 0.85
#: Corrections of safety-critical capabilities and the reviews of them: other
#: records wait on a capability's approval.
CAPABILITY_PRIORITY = 0.88
VERDICTS = ("confirmed", "unsupported", "contradicted", "unclear")
RECOMMENDATIONS = ("approve", "revise", "reject")


class Finding(_Clipped):
    """One claim of the record, checked against a source."""
    attribute: str = "claim"
    claim: str = Field(min_length=3, max_length=600)
    verdict: str = "unclear"
    value: Any = None
    source_url: str | None = Field(default=None, max_length=2000)
    source_title: str = Field(default="", max_length=400)
    locator: str = Field(default="", max_length=300)
    note: str = Field(default="", max_length=1000)

    @field_validator("attribute", mode="before")
    @classmethod
    def _attribute(cls, value):
        text = re.sub(r"[^a-z0-9_.-]+", "_", str(value or "").strip().lower()).strip("_")[:60]
        return text if re.fullmatch(r"[a-z][a-z0-9_.-]{1,59}", text) else "claim"

    @field_validator("verdict", mode="before")
    @classmethod
    def _verdict(cls, value):
        return _choice(value, VERDICTS, "unclear")

    @field_validator("source_title", "locator", "note", mode="before")
    @classmethod
    def _empty(cls, value):
        # A finding with no source comes back with nulls here; jobs 1661
        # and 1666 were refused three times each for it (2026-12-15).
        return "" if value is None else value

    @field_validator("source_url", mode="before")
    @classmethod
    def _url(cls, value):
        text = str(value or "").strip()
        return text if re.match(r"^https?://", text) else None


class Correction(_Clipped):
    """A correcting review's changes to a candidate technology (instruction
    of 2026-12-26, targeted closure): only the fields it gives change, each
    given whole; the sources it relies on are its confirmed findings. withdraw
    names the record's published statements (claims[].id) that are wrong,
    repeated or about the record rather than the technology (approval review
    of 2026-12-26: internal commentary in public content). A capability is
    corrected the same way (maintainer 2026-12-29); drop_requires names the
    capabilities it wrongly requires, by code. Requirements are only added
    by the maintainer."""
    description: str | None = Field(default=None, max_length=2000)
    failure_modes: list[str] | None = None
    comparison: dict[str, str] | None = None
    external_dependencies: list[str] | None = None
    withdraw: list[int] = Field(default_factory=list, max_length=40)
    drop_requires: list[str] = Field(default_factory=list)
    note: str = Field(default="", max_length=1000)

    @field_validator("failure_modes", "external_dependencies", mode="before")
    @classmethod
    def _lists(cls, value):
        return None if value is None else _texts(value)

    @field_validator("drop_requires", mode="before")
    @classmethod
    def _codes(cls, value):
        return [] if value is None else _texts(value, 20, 200)

    @field_validator("withdraw", mode="before")
    @classmethod
    def _ids(cls, value):
        values = value if isinstance(value, list) else []
        return [int(v) for v in values if str(v).strip().isdigit()][:40]

    @field_validator("comparison", mode="before")
    @classmethod
    def _comparison(cls, value):
        if not isinstance(value, dict):
            return None
        return {k: str(v)[:300] for k, v in value.items() if k in COMPARISON and v is not None}

    @field_validator("description", mode="before")
    @classmethod
    def _description(cls, value):
        text = str(value or "").strip()
        return text if len(text) >= 20 else None

    def changes(self) -> dict[str, Any]:
        return {k: v for k, v in self.model_dump(exclude={"note", "withdraw", "drop_requires"}).items()
                if v is not None}


class GraphReview(_Clipped):
    recommendation: str
    summary: str = Field(min_length=10, max_length=2000)
    findings: list[Finding] = Field(default_factory=list, max_length=40)
    missing_hazards: list[str] = Field(default_factory=list)
    unchecked: list[str] = Field(default_factory=list)
    supported_maturity: Any = None
    correction: Correction | None = None

    @field_validator("recommendation", mode="before")
    @classmethod
    def _recommendation(cls, value):
        text = str(value or "").strip().lower()
        if text not in RECOMMENDATIONS:
            raise ValueError(f"recommendation must be one of {list(RECOMMENDATIONS)}")
        return text

    @field_validator("missing_hazards", "unchecked", mode="before")
    @classmethod
    def _lists(cls, value):
        return _texts(value, 20, 400)


class GraphReviewResult(BaseModel):
    review: GraphReview


def latest_review(cur, subject_type: str, subject_id: int,
                  revision: int | None = None) -> dict | None:
    """The newest review of a record (of that revision, if given)."""
    cur.execute(
        "SELECT * FROM graph_reviews WHERE subject_type = %s AND subject_id = %s "
        "AND (%s::bigint IS NULL OR revision = %s) ORDER BY created_at DESC, id DESC LIMIT 1",
        (subject_type, subject_id, revision, revision))
    return cur.fetchone()


def _careful_capabilities(cur) -> list[dict]:
    """The candidate capabilities that are safety-critical or medical."""
    cur.execute(
        "SELECT cap.* FROM capabilities cap WHERE cap.status = 'candidate' AND "
        "(cap.safety_critical OR EXISTS (SELECT 1 FROM capability_links l JOIN need_categories c "
        " ON c.id = l.category_id WHERE l.capability_id = cap.id AND l.status = 'active' "
        " AND c.name = ANY(%s))) ORDER BY cap.id", (list(MEDICAL),))
    return cur.fetchall()


def capabilities_to_correct(cur) -> list[tuple[dict, dict]]:
    """Those whose current revision's latest review recommends revise, each
    with that review."""
    out = []
    for row in _careful_capabilities(cur):
        latest = latest_review(cur, "capability", row["id"])
        if (latest is not None and latest["revision"] == row["revision"]
                and latest["recommendation"] == "revise"):
            out.append((row, latest))
    return out


def review_due(cur) -> list[tuple[str, dict]]:
    """Candidates that need an independent review: safety-critical ones, and
    medical ones (records in or serving the health and early-life
    categories). A review covers one revision; a changed candidate is
    reviewed again."""
    medical = list(MEDICAL)
    cur.execute(
        "SELECT n.* FROM needs n JOIN need_categories c ON c.id = n.category_id "
        "WHERE n.status = 'candidate' AND c.name = ANY(%s) ORDER BY n.id", (medical,))
    due = [("need", r) for r in cur.fetchall()]
    due += [("capability", r) for r in _careful_capabilities(cur)]
    cur.execute(
        "SELECT i.* FROM implementations i WHERE i.status = 'candidate' AND "
        "(i.safety_critical OR EXISTS (SELECT 1 FROM capability_links l JOIN need_categories c "
        " ON c.id = l.category_id WHERE l.capability_id = i.capability_id AND l.status = 'active' "
        " AND c.name = ANY(%s))) ORDER BY i.id", (medical,))
    due += [("implementation", r) for r in cur.fetchall()]
    return [(kind, row) for kind, row in due
            if latest_review(cur, kind, row["id"], row["revision"]) is None]


def _review_record(cur, kind: str, row: dict) -> dict[str, Any]:
    if kind == "need":
        cur.execute("SELECT name, layer FROM need_categories WHERE id = %s", (row["category_id"],))
        category = cur.fetchone()
        record = {k: row[k] for k in ("code", "name", "desired_state", "minimum_threshold",
                                      "baseline_threshold", "improved_threshold",
                                      "improvements", "baseline_status", "baseline_note")}
        return {**record, "category": category["name"], "layer": category["layer"]}
    if kind == "capability":
        detail = capability_detail(cur, row["id"])
        return {**detail["capability"],
                "serves": [{k: l[k] for k in ("category", "need", "relevance", "note", "state",
                                              "source", "locator")} for l in detail["serves"]
                           if l["status"] == "active"],
                # Nor is a dropped edge (review 783 asked for the removal of one
                # rejected the day before).
                "requires": [{k: d[k] for k in ("requires", "kind", "note", "state")}
                             for d in detail["requires"] if d["status"] == "active"],
                # A rejected record is no longer the capability's: listing it
                # sent reviews back for records already gone (review 579, 2026-12-26).
                "implementations": [{k: i[k] for k in ("code", "name", "pathway", "bootstrap")}
                                    for i in detail["implementations"]
                                    if i["status"] != "rejected"]}
    supported = _supported(cur, [row["id"]])
    cur.execute("SELECT code, name, description FROM capabilities WHERE id = %s",
                (row["capability_id"],))
    capability = cur.fetchone()
    _technologies(cur, [row])
    return {**_implementation(row, supported), "capability": capability}


def review_input(cur, kind: str, row: dict) -> dict[str, Any]:
    """The job input for an independent review of one candidate."""
    assessments = _assessments(cur, kind, row["id"])
    keys = {a["source"] for a in assessments if a.get("source")}
    record = _review_record(cur, kind, row)
    # What the reviewer is told about the record is what the record is
    # (follow-up audit 2026-12-22): the ranking step reviews ordinary candidate
    # technologies with this brief too.
    careful = bool(row.get("safety_critical")) or _medical(
        cur, {v: k for k, v in NODES.items()}[kind], row)
    why = ("It is safety-critical or medical: you are its independent check before the "
           "maintainer decides on it, and health and safety material needs conservative "
           "inference: an unknown stays unknown. " if careful else
           "It is not classified safety-critical or medical: this review checks that it "
           "is sound before it is approved. If you find it should be classified "
           "safety-critical, say so first in the summary. ")
    maturity = ""
    subject = ""
    if kind == "implementation":
        maturity = ("Always give one evidence_maturity finding, with value E0-E5 and the "
                    "source that establishes it. supported_maturity is the evidence maturity "
                    "the sources you checked establish (E0 concept, E1 prototype, E2 "
                    "independently replicated, E3 field deployed, E4 established engineering, "
                    "E5 industrial commodity), or null. ")
        keys |= {s for s in (v.get("source_id") for v in row["validation"].values()) if s}
        if row.get("kind") in REALISING:
            cur.execute("SELECT name FROM implementations WHERE id = %s", (row["technology_id"],))
            technology = cur.fetchone()
            name = technology["name"] if technology else "it names"
            subject = (f"This record is one design of the technology {name}: supported_maturity "
                       "is the evidence for this design only; missing evidence for it says "
                       "nothing about the technology. " if row["kind"] == "design" else
                       f"This record is a reference about the technology {name}: a publication "
                       "or design tool, not a design. Check that it says what the record "
                       "claims and that its method is sound; supported_maturity is how "
                       "established the reference is in use. ")
        else:
            # The basis of the approval review of 2026-12-26 (publication 85849b80).
            subject = ("This record is a technology, not one product or design: "
                       "supported_maturity is how established the technology is in general, "
                       "from engineering references and field use. Its page must let a reader "
                       "decide on it: how it works (the mechanism), when to choose it over "
                       "the alternatives, at least one material limitation, and traceable "
                       "evidence for each; one short worked example can show several. "
                       "Drawings, bills of materials, cost estimates and build tests belong "
                       "to designs: do not ask them of a technology. Each confirmed finding "
                       "is published on its page as a cited statement, so word its claim as "
                       "a plain sentence about the technology. Give a description finding "
                       "(unsupported) for each of the four the record lacks, and for public "
                       "text (description, claims) that repeats itself, lists equipment "
                       "without what each item does, is a placeholder, talks about the "
                       "record, its review or its sources rather than the technology, "
                       "states hazards out of proportion to the use, or cites a reference "
                       "that does not bear on the claim. Recommend approve only when the "
                       "four are present and sourced. ")
    cur.execute("SELECT key, title, uri, revision FROM graph_sources WHERE key = ANY(%s) "
                "OR id = ANY(%s) ORDER BY key",
                ([k for k in keys if isinstance(k, str)], [k for k in keys if isinstance(k, int)]))
    sources = cur.fetchall()
    return {
        "subject_type": kind, "subject_id": row["id"], "revision": row["revision"],
        "proposed_by": row["proposed_by"],
        "record": record,
        "claims": [{k: a[k] for k in ("id", "attribute", "value", "state", "source", "locator",
                                      "basis", "assessor")} for a in assessments],
        "sources": sources,
        "instructions": (
            "Independently review this candidate record in Applied Commons' capability "
            "graph. It was drafted by someone else (proposed_by): do not take its claims "
            "on trust. " + why + "Check each material claim, such as evidence maturity, "
            "validation answers, performance figures and thresholds, hazards and failure "
            "modes, and bootstrap level, against the cited source or other reputable "
            "sources you retrieve yourself (standards bodies, WHO and other UN agencies, "
            "peer-reviewed studies, established engineering references, practitioner "
            "organisations). Applied Commons' own pages do not count. Review thoroughly "
            "and report briefly. Give a finding only where it changes or establishes "
            "something: a claim a source contradicts (contradicted: give the source), a "
            "material claim you found nothing for either way (unsupported) or could not "
            "settle (unclear), and each threshold, limit or safety figure you confirmed "
            "(confirmed: give the source URL and the page or section), so the record can "
            "cite it. A claim that simply holds needs no finding: the summary says the "
            "rest hold. Each finding gives attribute (what the claim is about, e.g. "
            "evidence_maturity, threshold, hazard, description), the claim and the "
            "verdict. " + maturity + subject + "Where the claims hold a risk rating "
            "(risk.severity S1-S4, risk.likelihood L1-L4) that you would put higher, give "
            "a finding with that attribute, your value and the reason. List hazards and failure modes the "
            "record misses, each as a plain statement for the record with its source in "
            "brackets (no URLs, no notes about the record or the review). "
            "recommendation: approve (the material claims hold; missing hazards do not "
            "by themselves require revise), revise (a material claim is wrong or a "
            "serious hazard is unaddressed: every change the record needs is a finding "
            "or a missing hazard, and the summary says what to change) or reject (unsafe "
            "or wrong). List only what you could not check. The summary is one to three "
            "sentences. " + research._COMMON
        ),
        "output_format": (
            '{"summary": "<one to three sentences>", "review": {"recommendation": '
            '"approve|revise|reject", "summary": "", "findings": [{"attribute": '
            '"evidence_maturity", "claim": "", "verdict": "confirmed|unsupported|'
            'contradicted|unclear", "value": "E3", "source_url": "<url>", '
            '"source_title": "", "locator": "<page or section>", "note": ""}], '
            '"missing_hazards": [""], "unchecked": [""], "supported_maturity": "E3"}, '
            '"evidence": [{"source_uri": "<url>", "title": "", "source_type": ""}]}'
        ),
    }


def _within(value: Any, maturity: tuple) -> bool:
    """Whether an evidence level lies in the review's supported range."""
    level = parse_range(value, "E", 5)
    return (level is not None and maturity[0] is not None
            and maturity[0] <= level[0] <= maturity[1])


#: A reviewer's note to the maintainer inside a hazard, rather than the hazard.
_VOICE = (r"absent from|not listed|named in the record|not named|the record|this review|not "
          r"sourced|could not verify|unverified|caveat|listed conservatively|not separately "
          r"retrieved|general knowledge|failure_modes|the description|the parent capability|"
          r"capability's|most important omission|already listed|already in|not addressed|"
          r"omits|omitted from|does not (?:address|mention|cover|list)|not mentioned|not "
          r"represented|record should|record must|only implies|already lists|cannot "
          r"(?:independently )?verify|unavailable from|this environment")
_NOTE = re.compile(r"\s*\([^()]*\b(?:" + _VOICE + r")[^()]*\)", re.I)
_URL = re.compile(r"\s*[-–—]?\s*https?://[^\s()\[\]]+")
_EMPTY = re.compile(r"\s*\([\s,;]*\)")
_CUT = re.compile(r"\s+but\s|[;:]\s|\s[-–—]\s|,\s")
HAZARD_CHARS = 600


def _clause(text: str) -> str:
    """A clause of a hazard with its note about the record or the review cut
    off at the boundary before it; empty when the note is the clause."""
    voice = re.search(_VOICE, text, re.I)
    if voice is None:
        return text
    cuts = [m.start() for m in _CUT.finditer(text, 0, voice.start())]
    return text[:cuts[-1]].rstrip(" ;,") + "." if cuts else ""


def review_hazard(text: Any) -> str | None:
    """A hazard a review lists, as a failure mode for the record: the
    reviewer's notes and URLs taken out. None when what is left is cut off,
    unbalanced or too short to say anything (the maintenance pass counts
    those)."""
    t = _URL.sub("", str(text or "")).strip()
    t = re.sub(r"\s*[,;]\s*\)", ")", _EMPTY.sub("", t))
    t = _NOTE.sub("", t).strip(" ;,")
    if t.endswith(research.ELLIPSIS):
        end = max(t.rfind(". "), t.rfind("; "))
        t = t[:end + 1].rstrip(";") if end > 20 else ""
    t = " ".join(c for c in map(_clause, re.split(r"(?<=[.;])\s+", t)) if c).strip(" ;,")
    if len(t) < 20 or len(t) > HAZARD_CHARS or t.count("(") != t.count(")"):
        return None
    t = t[0].upper() + t[1:]
    return t if t.endswith((".", ")", "?", "!")) else t + "."


def store_review(cur, job: dict, result: GraphReviewResult) -> dict[str, Any]:
    """Record the review against the revision it checked, and its sourced
    findings as assessments by the reviewer (sources it cites are added)."""
    payload = job["input"] or {}
    kind, subject_id = payload.get("subject_type"), payload.get("subject_id")
    table = {v: k for k, v in NODES.items()}.get(kind)
    if table is None:
        raise ValueError("graph-review job without a subject")
    cur.execute(f"SELECT code FROM {table} WHERE id = %s", (subject_id,))
    subject = cur.fetchone()
    if subject is None:
        return {"review": None, "note": "the record no longer exists"}
    r = result.review
    reviewer = f"ac-research worker (graph-review job {job['id']})"
    maturity = (parse_range(r.supported_maturity, "E", 5) if kind == "implementation"
                else None) or (None, None)
    cur.execute(
        "INSERT INTO graph_reviews (subject_type, subject_id, revision, job_id, reviewer, "
        "recommendation, summary, findings, missing_hazards, unchecked, supported_maturity_min, "
        "supported_maturity_max) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
        "RETURNING id",
        (kind, subject_id, payload.get("revision") or 0, job["id"], reviewer, r.recommendation,
         r.summary, Jsonb([f.model_dump() for f in r.findings]), Jsonb(r.missing_hazards),
         Jsonb(r.unchecked), maturity[0], maturity[1]))
    review_id = cur.fetchone()["id"]
    sources, assessments = {}, []
    for f in r.findings:
        if f.source_url:
            host = re.sub(r"^https?://(www\.)?", "", f.source_url).split("/")[0]
            sources[f.source_url[:200]] = SourceIn(
                key=f.source_url[:200], family=host or "web", source_type="web",
                title=f.source_title or f.source_url[:400], uri=f.source_url)
        state = {"confirmed": "SUPPORTED", "contradicted": "CONFLICTED"}.get(f.verdict, "UNKNOWN")
        if state == "SUPPORTED" and not f.source_url:
            state = "INFERRED"
        if (state == "CONFLICTED" and f.attribute == "evidence_maturity" and f.source_url
                and _within(f.value, maturity)):
            # The source supports the level it gives; "contradicted" is about the
            # record's earlier claim, which the review's maturity replaces
            # (maintainer 2026-12-20). The verdict stays in the basis.
            state = "SUPPORTED"
        value = f.value if f.attribute in RANGES and f.value is not None else f.claim
        assessments.append(AssessmentIn(
            subject_type=kind, subject=subject["code"], attribute=f.attribute, value=value,
            state=state, source=f.source_url[:200] if f.source_url else None,
            locator=f.locator, basis=f"{f.verdict}: {f.note}"[:1000]))
    applied = apply_update(cur, GraphUpdate(
        origin="applied-commons", proposed_by=reviewer, job_id=job["id"],
        summary=f"Independent review {review_id}: {r.recommendation}",
        sources=list(sources.values()), assessments=assessments))
    return {"review": review_id, "recommendation": r.recommendation,
            "assessments": applied["counts"].get("assessments_created", 0)}
