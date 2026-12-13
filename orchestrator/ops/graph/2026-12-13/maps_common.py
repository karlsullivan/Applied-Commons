"""Shared helpers for the capability-map data (handovers 2026-12-13).

Each map is declared once here; build_maps.py turns the declarations into
graph updates and research tasks, validates them and posts them."""

MAPS = []          # every Map, in declaration order
TASKS = []         # every research task
PACKS = ("AC-BP-WB", "AC-BP-SH", "AC-BP-ST", "AC-BP-DR", "AC-BP-PB", "AC-BP-CH")
PROPOSED_BY = "Claude Code (claude-opus-5-5), capability-map handovers 2026-12-13"

# Place names that must never reach public records (the proving ground is
# named only at country level), as SHA-256 of the lowercase word or word
# pair, so this public file does not name them.
FORBIDDEN_SHA256 = frozenset({
    "74358ef1a5dbe17bf2974a9442afc9b4f1b65ab3d187249e7d58ef19117eb3fa",
    "f819ca73a64d33cd290b6b2033948f562c672f80cfb3fade231ecf0c5bd343d1",
    "36d2c3997d6b67084312734d8b84f1db57ed93904bf565eda54318951029a0da",
    "9307bc48547715ba4e61d24cfcce0f39f39db1f3149317a08712b4b068837eb0",
    "9edd0f65bb3db1fbf03443452ce793dbe7567aedc74397a63b834c4169690d66",
    "e63813b5bbb333172cb5f3024bd8d1005f8687be6142630ad2246deb21a1ce40",
    "67b559462968f630b0fdf50ebb0938315163e9a45551989cc93b226451ae1bc2",
})

AC_PROPOSED = "ac-proposed"
EXTERNAL = "external"
LEGAL = "legal"

DESK = ("Desk research: published manuals, extension bulletins, official guidance and "
        "manufacturer documentation; only the sections that answer the question; no whole "
        "standards; no site measurements or claims about the pilot site.")
FIELD = ("Field work by a person on site: observations and records only; no construction, "
         "excavation, electrical or other qualified work; no personal data in public records.")


def R(name, access, note="", pack=None, impl=None):
    """A route to a capability."""
    r = {"name": name, "access": access}
    if note:
        r["note"] = note
    if pack:
        r["pack"] = pack
    if impl:
        r["implementation"] = impl
    return r


def C(name, description, routes, risks=(), gaps=(), sc=False, purpose=""):
    """A new capability."""
    return {"new": True, "name": name, "description": description, "routes": list(routes),
            "failure_modes": list(risks), "uncertainties": list(gaps),
            "safety_critical": sc, "purpose": purpose}


def V(**fields):
    """A revision of an existing candidate capability: the fields given
    replace the record's; failure_modes and uncertainties are added to."""
    return {"new": False, **fields}


def A(*items):
    return {"all": list(items)}


def Y(*items):
    return {"any": list(items)}


class Map:
    def __init__(self, key, need, category, family, name, desired, levels, **fields):
        self.key, self.need, self.category, self.family = key, need, category, family
        self.name, self.desired, self.levels = name, desired, levels
        self.fields = fields
        self.nodes, self.deps, self.links, self.rules = [], [], [], []
        self.improvements = fields.pop("improvements", [])
        self.baseline_note = fields.pop("baseline_note", "")
        self.reopen = fields.pop("reopen", False)
        MAPS.append(self)

    def node(self, key, code, spec=None, optional=False, note=""):
        self.nodes.append({"key": key, "code": code, "spec": spec, "optional": optional,
                           "note": note})

    def dep(self, a, b, kind="requires", group="", cond="", note=""):
        self.deps.append({"a": a, "b": b, "kind": kind, "group": group, "cond": cond,
                          "note": note})

    def link(self, code, relevance="supporting", note=""):
        self.links.append({"code": code, "relevance": relevance, "note": note})

    def rule(self, level, label, expr, note=""):
        self.rules.append({"level": level, "label": label, "expr": expr, "note": note})


def T(key, kind, mp, nodes, title, question, decision, deliverable, stop, next_action,
      boundaries=None, reviewer="maintainer", priority=3, active=False, stage=None,
      depends=(), reuses=(), sources=()):
    """A bounded research task on a map node."""
    TASKS.append({
        "key": f"map:{mp}:{key}", "kind": kind, "map": mp, "nodes": list(nodes),
        "title": title, "priority": priority,
        "detail": {"map": mp, "question": question, "decision": decision,
                   "boundaries": boundaries or (FIELD if kind == "field-work" else DESK),
                   "deliverable": deliverable, "stop_condition": stop,
                   "next_action": next_action, "reviewer": reviewer, "active": active,
                   "stage": stage, "depends_on": [f"map:{mp}:{d}" if ":" not in d else d
                                                  for d in depends],
                   "reuses": list(reuses), "sources": list(sources)}})


# New graph sources (handover source registers R1-R9 and S1-S7). Keys that
# already exist in the graph are reused, never re-entered: R4 is
# esmap-mtf-2015, R5 who-housing-health-2018, R8 who-gsh-2018.
SOURCES = [
    {"key": "ilo-wise-manual", "family": "ilo", "source_type": "book_manual",
     "title": "ILO, Global Manual for WISE - Work Improvements in Small Enterprises",
     "uri": "https://www.ilo.org/resource/training-material/global-manual-wise-work-improvements-small-enterprises",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "ilo-wood-workshop", "family": "ilo", "source_type": "book_manual",
     "title": "ILO, Safety and health at the wood workshop",
     "uri": "https://www.ilo.org/publications/safety-and-health-wood-workshop",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "atelier-paysan-library", "family": "atelier-paysan", "source_type": "technical_collection",
     "title": "L'Atelier Paysan, farmer self-build tool library (research lead; audit each design)",
     "uri": "https://latelierpaysan.org/", "source_quality": "medium",
     "source_authority": "practitioner"},
    {"key": "nchfp-preservation", "family": "usda-nchfp", "source_type": "established_engineering",
     "title": "National Center for Home Food Preservation: preservation methods and USDA guide access",
     "uri": "https://nchfp.uga.edu/how/home.html", "source_quality": "high",
     "source_authority": "established-reference"},
    {"key": "usda-fpl-air-drying", "family": "usda-fpl", "source_type": "book_manual",
     "title": "USDA Forest Products Laboratory, Air drying of lumber",
     "uri": "https://research.fs.usda.gov/treesearch/5730", "source_quality": "high",
     "source_authority": "established-reference"},
    {"key": "who-ssp-2022", "family": "who", "source_type": "standard",
     "title": "WHO, Sanitation safety planning, second edition (2022)",
     "uri": "https://www.who.int/publications/i/item/9789240062887", "source_quality": "high",
     "source_authority": "standards-body"},
    {"key": "ilo-rural-roads-7-8", "family": "ilo", "source_type": "book_manual",
     "title": "ILO, Building Rural Roads, chapters 7-8",
     "uri": "https://www.ilo.org/resource/building-rural-roads-chapter-7-8",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "fao-vgssm", "family": "fao", "source_type": "standard",
     "title": "FAO, Voluntary Guidelines for Sustainable Soil Management",
     "uri": "https://www.fao.org/land-water/home/voluntary-guidelines-for-sustainable-soil-management/",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "fao-recarbonizing-soils", "family": "fao", "source_type": "book_manual",
     "title": "FAO, Recarbonizing global soils: a technical manual of recommended management practices",
     "uri": "https://www.fao.org/family-farming/detail/en/c/1630083/",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "epa-waste-hierarchy", "family": "us-epa", "source_type": "web",
     "title": "US EPA, Non-Hazardous Materials and Waste Management Hierarchy (not Estonian waste law)",
     "uri": "https://www.epa.gov/smm/sustainable-materials-management-non-hazardous-materials-and-waste-management-hierarchy",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "who-cbr-2010", "family": "who", "source_type": "book_manual",
     "title": "WHO, Community-based rehabilitation guidelines (participation and referral; not clinical procedure)",
     "uri": "https://www.who.int/publications/i/item/9789241548052", "source_quality": "high",
     "source_authority": "established-reference"},
    {"key": "ilo-start-coop", "family": "ilo", "source_type": "book_manual",
     "title": "ILO, Start.COOP: step-by-step tool to start a cooperative (training guide)",
     "uri": "https://www.ilo.org/publications/startcoop-step-step-tool-start-cooperative-training-guide",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "ilo-coop-training", "family": "ilo", "source_type": "web",
     "title": "ILO, Cooperatives and the social and solidarity economy: education and training "
              "(Think.COOP, Start.COOP, Manage.COOP, My.COOP, Start.CareCoop)",
     "uri": "https://www.ilo.org/cooperatives-and-social-and-solidarity-economy-education-and-training",
     "source_quality": "high", "source_authority": "established-reference"},
    {"key": "ilo-my-coop", "family": "ilo", "source_type": "book_manual",
     "title": "ILO, My.COOP: Managing your agricultural cooperatives",
     "uri": "https://www.ilo.org/publications/mycoop-managing-your-agricultural-cooperatives",
     "source_quality": "high", "source_authority": "established-reference"},
]
