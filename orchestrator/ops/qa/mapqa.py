"""Deterministic QA of the capability maps (QA release 2026-12-13).

Reads a graph export (GET /graph/export?candidates=true) and, optionally,
the research tasks (GET /library/tasks) and the published site's counts.
Reports findings in three classes: error (a structural defect), warning (a
defect or contradiction that needs a decision) and gap (an open research or
verification question, which is not a defect unless something claims to
pass over it). Nothing here calls a model: a model may suggest a finding,
never close one.

Acceptance (evaluate_level) is the rule for when a map level counts as met.
Presence of a capability, a design or a research result is never enough:
a level is satisfied only within an envelope where every required
capability has an operating implementation with specific evidence, every
criterion has an evidenced value that meets its target, every PER set is
covered member by member, and every safety-critical capability has the
approval its jurisdiction requires.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

LEVELS = ("minimum", "baseline", "improved")
RULE_OPS = ("all", "any", "if", "per")
DEP_KINDS = ("requires", "benefits-from", "feedback")
VALUE_STATES = ("evidenced", "calculated", "estimated", "assumed", "unknown", "n/a")
# Fields a complete level definition carries (section 4.2 of the release).
LEVEL_FIELDS = ("outcome", "demand", "conditions", "capacity", "criteria", "safety",
                "verification", "evidence", "unknowns")
STATES = ("acceptance criteria incomplete", "acceptance criteria defined",
          "implementation route selected", "implementation available", "validation pending",
          "partially satisfied", "satisfied within a defined operating envelope",
          "not satisfied", "unknown")
# Approval steps, weakest first (section 12). A safety-critical capability
# needs at least competent-person review, and regulatory approval where its
# jurisdiction requires one, before any level using it can be satisfied.
APPROVALS = ("research evidence", "preliminary design", "engineering verification",
             "competent-person review", "regulatory approval", "physical testing",
             "operational authorisation")
SITE_WORDS = re.compile(r"\bproving ground\b|\bthe site\b|\bon site\b|\bbarn\b", re.I)
AGENT_WORDS = re.compile(
    r"\b(I|we) (searched|found|could not|was unable|will|retrieved|looked)\b|\blet me\b|"
    r"\bsearch results?\b|\bthe (agent|worker|assistant)\b|\bthis (task|job|run)\b|"
    r"\bas an AI\b|\bnot (yet )?(found|retrieved) in (the )?search", re.I)


@dataclass
class Finding:
    check: str
    severity: str            # error | warning | gap
    record: str              # map, capability, rule, dependency, route, task
    requirement: str
    observed: str
    corrective_action: str
    evidence: str = ""       # how to reproduce: the export path that shows it
    id: str = field(default="")

    def __post_init__(self) -> None:
        if not self.id:
            h = hashlib.sha1(f"{self.check}|{self.record}|{self.observed}".encode()).hexdigest()
            self.id = f"NCR-{self.check}-{h[:8]}"


# ---------------------------------------------------------------- loading

@dataclass
class Graph:
    export: dict
    caps: dict[str, dict]
    maps: list[dict]          # needs that carry a map
    needs: list[dict]
    deps: list[dict]
    impls: dict[str, dict]

    @classmethod
    def from_export(cls, export: dict) -> "Graph":
        return cls(export=export,
                   caps={c["code"]: c for c in export.get("capabilities") or []},
                   maps=[n for n in export.get("needs") or [] if n.get("map")],
                   needs=list(export.get("needs") or []),
                   deps=list(export.get("dependencies") or []),
                   impls={i["code"]: i for i in export.get("implementations") or []})


def rule_refs(expr: Any) -> set[str]:
    """Capability codes an expression names (strings are capability codes)."""
    if isinstance(expr, str):
        return {expr}
    if not isinstance(expr, dict) or len(expr) != 1:
        raise ValueError(f"not a rule expression: {str(expr)[:80]}")
    (op, val), = expr.items()
    if op not in RULE_OPS:
        raise ValueError(f"unknown operator {op!r}")
    if op in ("all", "any"):
        if not isinstance(val, list) or not val:
            raise ValueError(f"{op} needs a non-empty list")
        return set().union(*(rule_refs(v) for v in val))
    if op == "if":
        if not isinstance(val, dict) or not str(val.get("condition") or "").strip() or "then" not in val:
            raise ValueError("if needs a condition and then")
        return rule_refs(val["then"])
    if not isinstance(val, dict) or not val.get("set") or "each" not in val:
        raise ValueError("per needs a set and each")
    return rule_refs(val["each"])


def mandatory_refs(expr: Any) -> set[str]:
    """Codes required unconditionally: inside all, outside any/if/per."""
    if isinstance(expr, str):
        return {expr}
    (op, val), = expr.items()
    if op == "all":
        return set().union(*(mandatory_refs(v) for v in val))
    return set()


# --------------------------------------------------------------- inventory

def inventory(g: Graph, tasks: list[dict] | None = None) -> dict:
    entries = [(m["map"]["key"], n["capability"]) for m in g.maps for n in m["map"].get("nodes") or []]
    in_maps = {c for _, c in entries}
    consumers = collections.defaultdict(list)
    for key, c in entries:
        consumers[c].append(key)
    routes = [(c["code"], r) for c in g.caps.values() for r in c.get("routes") or []]
    named = {r.get("pack") for _, r in routes if r.get("pack")} | {
        p for m in g.maps for p in m["map"].get("candidate_packs") or []}
    packs = sorted({p.split()[0] for p in named if re.match(r"AC-BP-[A-Z]+\b", p)})
    pack_ideas = sorted(p for p in named if not re.match(r"AC-BP-[A-Z]+\b", p))
    map_tasks = [t for t in tasks or [] if str(t.get("key", "")).startswith("map:")]
    rows = []
    for m in g.maps:
        mp = m["map"]
        nodes = mp.get("nodes") or []
        codes = {n["capability"] for n in nodes}
        rules = collections.Counter(r.get("level") for r in mp.get("rules") or [])
        rows.append({
            "map": mp["key"], "need": m["code"], "name": m.get("name"), "status": m.get("status"),
            "entries": len(nodes), "optional": sum(1 for n in nodes if n.get("optional")),
            "rules": {lv: rules.get(lv, 0) for lv in LEVELS},
            "routes": sum(len(g.caps.get(c, {}).get("routes") or []) for c in codes),
            "dependencies_within": sum(1 for d in g.deps if d["capability"] in codes and d["requires"] in codes),
            "dependencies_out": sum(1 for d in g.deps if d["capability"] in codes and d["requires"] not in codes),
            "packs": sorted({r.get("pack") for c in codes for r in g.caps.get(c, {}).get("routes") or [] if r.get("pack")}
                            | set(mp.get("candidate_packs") or [])),
            "research_tasks": sum(1 for t in map_tasks if (t.get("detail") or {}).get("map") == mp["key"]),
        })
    dep_kinds = collections.Counter(
        (d["kind"], "if" if d.get("condition") else "", "any" if d.get("any_group") else "") for d in g.deps)
    return {
        "graph_revision": g.export.get("graph_revision"),
        "needs": len(g.needs),
        "needs_without_map": sorted(n["code"] for n in g.needs if not n.get("map")),
        "maps": len(g.maps),
        "maps_by_status": dict(collections.Counter(m.get("status") for m in g.maps)),
        "map_entries": len(entries),
        "unique_capabilities_in_maps": len(in_maps),
        "capabilities": len(g.caps),
        "capabilities_by_status": dict(collections.Counter(c.get("status") for c in g.caps.values())),
        "capabilities_in_no_map": sorted(set(g.caps) - in_maps),
        "capabilities_in_several_maps": {c: k for c, k in sorted(consumers.items()) if len(k) > 1},
        "routes": len(routes),
        "routes_by_access": dict(collections.Counter(r.get("access") for _, r in routes)),
        "routes_with_implementation": sum(1 for _, r in routes if r.get("implementation")),
        "implementations": len(g.impls),
        "dependencies": len(g.deps),
        "dependencies_by_kind": {"/".join(x for x in k if x): v for k, v in sorted(dep_kinds.items())},
        "packs_referenced": packs,
        "pack_ideas": pack_ideas,
        "research_tasks": len(tasks or []),
        "map_research_tasks": len(map_tasks),
        "per_map": rows,
    }


# ---------------------------------------------------------- structural checks

def check_structure(g: Graph) -> list[Finding]:
    out: list[Finding] = []
    add = out.append
    codes = [c.get("code") for c in g.export.get("capabilities") or []]
    for code, k in collections.Counter(codes).items():
        if k > 1:
            add(Finding("DUPID", "error", f"capability {code}", "capability codes are unique",
                        f"{k} records share the code", "merge or rename the duplicates",
                        "capabilities[].code"))
    for d in g.deps:
        rec = f"dependency {d['capability']} -> {d['requires']}"
        for end in (d["capability"], d["requires"]):
            if end not in g.caps:
                add(Finding("REF", "error", rec, "dependencies name existing capabilities",
                            f"{end} is not in the export", "fix or remove the dependency", "dependencies[]"))
        if d["kind"] not in DEP_KINDS:
            add(Finding("DEPKIND", "error", rec, f"kind is one of {DEP_KINDS}",
                        f"kind {d['kind']!r}", "use a defined relationship", "dependencies[].kind"))
        if d["kind"] != "requires" and d.get("any_group"):
            add(Finding("DEPANY", "warning", rec, "ANY groups hold alternatives of a requirement",
                        f"{d['kind']} edge in ANY group {d['any_group']!r}", "drop the group or make it a requirement",
                        "dependencies[].any_group"))
    groups = collections.defaultdict(list)
    for d in g.deps:
        if d.get("any_group"):
            groups[(d["capability"], d["any_group"])].append(d["requires"])
    for (cap, grp), alts in groups.items():
        if len(alts) < 2:
            add(Finding("ANYONE", "warning", f"dependency group {cap}:{grp}",
                        "an ANY group offers at least two alternatives",
                        f"one member: {alts[0]}", "make it a plain requirement or add the alternative",
                        "dependencies[].any_group"))
    loop = hard_cycle(g)
    if loop:
        add(Finding("CYCLE", "error", "dependencies", "no circular mandatory prerequisites "
                    "(feedback edges and conditional or alternative requirements excluded)",
                    " -> ".join(loop), "turn one edge into feedback or benefits-from, or split an "
                    "establishment dependency from an operating one", "dependencies[] kind=requires"))
    for m in g.maps:
        out += check_map(g, m)
    return out


def hard_cycle(g: Graph) -> list[str]:
    edges = collections.defaultdict(set)
    for d in g.deps:
        if d["kind"] == "requires" and not d.get("condition") and not d.get("any_group"):
            edges[d["capability"]].add(d["requires"])
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(u: str) -> list[str]:
        state[u] = 1
        stack.append(u)
        for v in sorted(edges[u]):
            if state.get(v) == 1:
                return stack[stack.index(v):] + [v]
            if not state.get(v):
                found = visit(v)
                if found:
                    return found
        stack.pop()
        state[u] = 2
        return []

    for u in sorted(edges):
        if not state.get(u):
            found = visit(u)
            if found:
                return found
    return []


def check_map(g: Graph, need: dict) -> list[Finding]:
    out: list[Finding] = []
    add = out.append
    mp = need["map"]
    key = mp.get("key") or need["code"]
    nodes = mp.get("nodes") or []
    node_caps = [n.get("capability") for n in nodes]
    optional = {n.get("capability") for n in nodes if n.get("optional")}
    for c, k in collections.Counter(node_caps).items():
        if k > 1:
            add(Finding("DUPNODE", "error", f"{key} {c}", "a capability appears once per map",
                        f"{k} nodes", "remove the duplicate node", f"needs[{need['code']}].map.nodes"))
    for k, n in collections.Counter(n.get("key") for n in nodes).items():
        if n > 1:
            add(Finding("DUPID", "error", f"{key} node {k}", "node keys are unique in a map",
                        f"{n} nodes share the key", "renumber", f"needs[{need['code']}].map.nodes"))
    for c in node_caps:
        if c not in g.caps:
            add(Finding("REF", "error", f"{key} node {c}", "map nodes name existing capabilities",
                        "capability not in the export", "fix the node", f"needs[{need['code']}].map.nodes"))
    rules = mp.get("rules") or []
    by_level = collections.defaultdict(list)
    referenced: set[str] = set()
    for r in rules:
        lv = r.get("level")
        rec = f"{key} {lv} rule"
        if lv not in LEVELS:
            add(Finding("LEVEL", "error", rec, f"level is one of {LEVELS}", f"level {lv!r}",
                        "fix the level", f"needs[{need['code']}].map.rules"))
            continue
        by_level[lv].append(r)
        try:
            refs = rule_refs(r.get("expr"))
        except ValueError as exc:
            add(Finding("RULEOP", "error", rec, "rule expressions use all, any, if, per",
                        str(exc), "rewrite the expression", f"needs[{need['code']}].map.rules"))
            continue
        referenced |= refs
        for c in sorted(refs - set(g.caps)):
            add(Finding("REF", "error", rec, "rules name existing capabilities", f"{c} not in the export",
                        "fix the rule", f"needs[{need['code']}].map.rules"))
        for c in sorted(refs & set(g.caps) - set(node_caps)):
            add(Finding("RULENODE", "error", rec, "rules name capabilities of the map",
                        f"{c} is not a node of {key}", "add the node or fix the rule",
                        f"needs[{need['code']}].map.rules"))
        for c in sorted(mandatory_refs(r.get("expr")) & optional):
            add(Finding("OPTMAND", "error", f"{rec}: {c}",
                        "a node marked optional is not required unconditionally",
                        f"{c} is optional but inside the {lv} ALL requirement",
                        "make the node mandatory, or state its condition with IF",
                        f"needs[{need['code']}].map.rules"))
    for lv in LEVELS:
        if not by_level.get(lv):
            add(Finding("NOLEVEL", "error", f"{key} {lv}", "every map has a minimum, baseline and improved gate",
                        f"no {lv} rule", f"define the {lv} gate, or state why the map has none",
                        f"needs[{need['code']}].map.rules"))
        elif len(by_level[lv]) > 1:
            add(Finding("LEVEL", "warning", f"{key} {lv}", "one gate per level",
                        f"{len(by_level[lv])} rules", "combine them with all", f"needs[{need['code']}].map.rules"))
    if by_level.get("baseline") and by_level.get("improved"):
        b = json.dumps(by_level["baseline"][0].get("expr"), sort_keys=True)
        i = json.dumps(by_level["improved"][0].get("expr"), sort_keys=True)
        th = ((mp.get("thresholds") or {}).get("improved") or {})
        if b == i and not (th.get("criteria") or th.get("capacity")):
            add(Finding("IMPSAME", "warning", f"{key} improved", "the improved level differs from baseline "
                        "in capabilities or in stated performance", "same capabilities, no performance criteria",
                        "state the improved performance or the added capability",
                        f"needs[{need['code']}].map.rules"))
    for n in nodes:
        if n.get("capability") in g.caps and n.get("capability") not in referenced:
            if not any(d["requires"] == n["capability"] for d in g.deps if d["capability"] in referenced):
                add(Finding("UNREACH", "warning", f"{key} node {n.get('key')} {n.get('capability')}",
                            "every node serves a gate or a capability that does",
                            "named by no rule and required by no gated capability",
                            "add it to a gate, link it, or drop it", f"needs[{need['code']}].map.nodes"))
    th = mp.get("thresholds") or {}
    for lv in LEVELS:
        d = th.get(lv) or {}
        missing = [f for f in LEVEL_FIELDS if not d.get(f)]
        if missing:
            add(Finding("LEVELDEF", "error", f"{key} {lv} definition",
                        "a level definition names outcome, demand, conditions, capacity, criteria, "
                        "safety, verification, evidence and unknowns",
                        "missing: " + ", ".join(missing), "complete the definition; mark values "
                        "unknown with a research task rather than inventing them",
                        f"needs[{need['code']}].map.thresholds.{lv}"))
        for kind in ("criteria", "capacity"):
            for i, c in enumerate(d.get(kind) or []):
                st = c.get("state")
                if st not in VALUE_STATES:
                    add(Finding("VALSTATE", "error", f"{key} {lv} {kind}[{i}]",
                                f"every value has a state in {VALUE_STATES}", f"state {st!r}",
                                "state how the value is known", f"thresholds.{lv}.{kind}"))
                if st == "unknown" and not c.get("research"):
                    add(Finding("UNKNOWN", "gap", f"{key} {lv} {kind}[{i}] {c.get('metric')}",
                                "an unknown value names the task that resolves it", "no research task",
                                "assign a bounded research task", f"thresholds.{lv}.{kind}"))
                if st in ("evidenced", "calculated") and not (c.get("source") or c.get("basis")):
                    add(Finding("PROV", "error", f"{key} {lv} {kind}[{i}] {c.get('metric')}",
                                "an evidenced or calculated value is traceable", "no source or basis",
                                "cite the source or mark the value estimated", f"thresholds.{lv}.{kind}"))
    text = " ".join(str(mp.get(f) or "") for f in ("geography", "boundary", "assumptions", "bottlenecks",
                                                    "users", "primary"))
    if SITE_WORDS.search(text):
        add(Finding("SITE", "warning", f"{key}", "universal map fields hold no site description; "
                    "site facts live in the site profile", "site-specific text in the map",
                    "move it to the site profile and reference the profile", f"needs[{need['code']}].map"))
    return out


def check_text(g: Graph) -> list[Finding]:
    """Agent commentary in canonical text (section 9)."""
    out = []
    def scan(rec: str, path: str, text: str) -> None:
        m = AGENT_WORDS.search(text or "")
        if m:
            out.append(Finding("AGENT", "warning", rec, "canonical text reads as reference material",
                               f"agent commentary: {text[max(0, m.start() - 40): m.end() + 40]!r}",
                               "rewrite as reviewed text; keep the raw note in research records", path))
    for c in g.caps.values():
        scan(f"capability {c['code']}", "capabilities[].description", c.get("description") or "")
        scan(f"capability {c['code']}", "capabilities[].purpose", c.get("purpose") or "")
        for r in c.get("routes") or []:
            scan(f"route {c['code']}: {r.get('name')}", "capabilities[].routes[].note", r.get("note") or "")
        for u in c.get("uncertainties") or []:
            scan(f"capability {c['code']}", "capabilities[].uncertainties", str(u))
    for i in g.impls.values():
        scan(f"implementation {i['code']}", "implementations[].description", i.get("description") or "")
    for m in g.maps:
        for n in m["map"].get("nodes") or []:
            scan(f"{m['map']['key']} node {n.get('key')}", "map.nodes[].note", n.get("note") or "")
    return out


def check_evidence(g: Graph) -> list[Finding]:
    """Evidence maturity claims against what supports them (section 8)."""
    out = []
    for i in g.impls.values():
        em = i.get("evidence_maturity") or {}
        claimed, supported = em.get("claimed"), em.get("supported")
        if claimed and not supported:
            out.append(Finding("EVCLAIM", "gap", f"implementation {i['code']}",
                               "evidence maturity is shown as supported, or as an unsupported claim",
                               f"claimed {claimed}, supported none", "show it as claimed until assessed",
                               "implementations[].evidence_maturity"))
        if i.get("safety_critical") and i.get("status") == "approved" and not supported:
            out.append(Finding("SAFEEV", "error", f"implementation {i['code']}",
                               "an approved safety-critical implementation has supported evidence",
                               "approved with no supported evidence level",
                               "return it to candidate or record the evidence",
                               "implementations[]"))
    return out


def check_tasks(tasks: list[dict]) -> list[Finding]:
    """Research readiness of the map tasks (section 13)."""
    need = {"question": "a specific knowledge gap", "decision": "the decision it supports",
            "deliverable": "expected deliverables", "stop_condition": "stopping conditions",
            "boundaries": "scope boundaries"}
    out = []
    for t in tasks:
        if not str(t.get("key", "")).startswith("map:"):
            continue
        d = t.get("detail") or {}
        missing = [v for k, v in need.items() if not str(d.get(k) or "").strip()]
        if missing:
            out.append(Finding("TASK", "warning", f"task {t['key']}", "a research task is bounded",
                               "missing " + ", ".join(missing), "complete the task or retire it",
                               "library/tasks[].detail"))
        if not d.get("evidence") and t.get("kind") == "capability-gap":
            out.append(Finding("TASKEV", "gap", f"task {t['key']}",
                               "a research task states what evidence answers it",
                               "no evidence requirement", "state the evidence required",
                               "library/tasks[].detail.evidence"))
    return out


# --------------------------------------------------------------- acceptance

def evaluate_level(level: dict, rule: Any, observed: dict, sets: dict | None = None,
                   conditions: dict | None = None) -> tuple[str, list[str]]:
    """The acceptance state of one map level, and the reasons for it.

    level: the definition (thresholds.<level>): LEVEL_FIELDS; criteria and
      capacity are lists of {metric, target, unit, compare (">=" or "<="), state}.
    rule: the level's expression over capability codes.
    observed: {"capabilities": {code: {"implementation": str|None,
      "operating": bool, "evidence": "specific"|"general"|None,
      "covers": {set: [members]}, "approval": one of APPROVALS or None,
      "approval_required": one of APPROVALS (default competent-person review),
      "safety_critical": bool}},
      "measurements": {metric: {"value": number|None, "state": VALUE_STATES}},
      "envelope": text}
    sets: {name: [members]} for PER.  conditions: {condition text: bool} for IF.
    """
    sets = sets or {}
    conditions = conditions or {}
    why: list[str] = []
    missing = [f for f in LEVEL_FIELDS if not level.get(f)]
    if missing:
        return STATES[0], ["definition missing " + ", ".join(missing)]
    caps = (observed or {}).get("capabilities") or {}
    if not caps and not (observed or {}).get("measurements"):
        return STATES[1], ["nothing observed"]

    def has(code: str, member: tuple[str, str] | None = None) -> bool:
        o = caps.get(code) or {}
        if not (o.get("implementation") and o.get("operating")):
            return False            # a design, tool or route alone is not the capability
        if member:
            s, x = member
            return x in (o.get("covers") or {}).get(s, [])
        return True

    partial_per: list[str] = []

    def met(expr: Any, member: tuple[str, str] | None = None) -> bool | None:
        """True, False, or None when a condition or set is not established."""
        if isinstance(expr, str):
            return has(expr, member)
        (op, val), = expr.items()
        if op in ("all", "any"):
            parts = [met(v, member) for v in val]
            if op == "all":
                return False if False in parts else (None if None in parts else True)
            return True if True in parts else (None if None in parts else False)
        if op == "if":
            c = conditions.get(val["condition"])
            if c is None:
                return None          # condition not established: unknown, never a pass
            return met(val["then"], member) if c else True
        members = sets.get(val["set"])
        if not members:
            return None              # the set is undefined: it cannot be covered
        parts = [met(val["each"], (val["set"], x)) for x in members]
        if True in parts and not all(p is True for p in parts):
            partial_per.append(val["set"])
        return False if False in parts else (None if None in parts else True)

    topo = met(rule)
    refs = rule_refs(rule)
    selected = [c for c in refs if (caps.get(c) or {}).get("route")]
    available = [c for c in refs if has(c)]
    if topo is None:
        why.append("a condition or set is not established")
    elif not topo:
        why.append("required capabilities not all operating")
    if partial_per:
        why.append("PER set covered only in part: " + ", ".join(partial_per))
    general = [c for c in refs if has(c) and (caps[c].get("evidence") != "specific")]
    if general:
        why.append("only general or no evidence for " + ", ".join(sorted(general)))
    unsafe = []
    for c in sorted(refs):
        o = caps.get(c) or {}
        if o.get("safety_critical") and has(c):
            need = o.get("approval_required") or "competent-person review"
            got = o.get("approval")
            if got not in APPROVALS or APPROVALS.index(got) < APPROVALS.index(need):
                unsafe.append(c)
    if unsafe:
        why.append("safety approval missing for " + ", ".join(unsafe))
    meas = (observed or {}).get("measurements") or {}
    unknown, failed, passed = [], [], []
    for c in list(level.get("criteria") or []) + list(level.get("capacity") or []):
        if c.get("state") == "n/a":
            continue
        m = meas.get(c.get("metric")) or {}
        v, st = m.get("value"), m.get("state")
        if v is None or st not in ("evidenced", "calculated") or c.get("target") is None:
            unknown.append(c.get("metric"))      # an unknown is never a pass
            continue
        ok = v >= c["target"] if c.get("compare", ">=") == ">=" else v <= c["target"]
        (passed if ok else failed).append(c.get("metric"))
    if unknown:
        why.append("not measured, not evidenced or target unknown: " + ", ".join(map(str, unknown)))
    if failed:
        why.append("below target: " + ", ".join(map(str, failed)))
    envelope = (observed or {}).get("envelope")
    if topo is True and envelope and not (general or unsafe or unknown or failed):
        return STATES[6], why
    if failed:
        return (STATES[5] if passed or topo is True else STATES[7]), why
    if topo is None:
        return STATES[8], why
    if topo is False:
        if partial_per:
            return STATES[5], why
        if available:
            return STATES[3], why
        return (STATES[2] if selected else STATES[1]), why
    if not envelope:
        why.append("no operating envelope stated")
    return STATES[4], why


# ------------------------------------------------------------ consolidation

THEMES = {
    "measurement and quality": r"measur|quality|inspect|test|calibrat",
    "electrical distribution": r"electr|distribut|wiring|power",
    "asset maintenance": r"maint|repair|servic|spares",
    "woodworking": r"wood|timber|joiner|carpent",
    "soil assessment": r"soil",
    "crop planning": r"crop|plan|rotation|season",
    "harvest handling": r"harvest|post-?harvest|clean",
    "skills and competence": r"skill|competen|train|learn",
    "economic assessment": r"econom|cost|price|financ|budget",
    "material handling": r"handl|lift|move|transport",
    "storage": r"stor|cellar|warehouse",
    "resource monitoring": r"monitor|meter|log|record",
}


def consolidation(g: Graph) -> list[dict]:
    """Capabilities in different maps that may be the same capability.
    A proposal only: merging needs the same outcome, competence, safety
    requirements and operating conditions (section 10)."""
    where = collections.defaultdict(set)
    for m in g.maps:
        for n in m["map"].get("nodes") or []:
            where[n["capability"]].add(m["map"]["key"])
    words = {c: set(re.findall(r"[a-z]{4,}", (g.caps[c]["name"] + " " + (g.caps[c].get("description") or "")).lower()))
             - STOP for c in where if c in g.caps}
    out = []
    for theme, pat in THEMES.items():
        rx = re.compile(pat, re.I)
        members = sorted(c for c in where if c in g.caps and rx.search(g.caps[c]["name"]))
        maps_ = {k for c in members for k in where[c]}
        if len(members) < 2 or len(maps_) < 2:
            continue
        pairs = []
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                if where[a] == where[b]:
                    continue
                j = len(words[a] & words[b]) / max(1, len(words[a] | words[b]))
                if j >= 0.2:
                    pairs.append({"a": a, "b": b, "similarity": round(j, 2)})
        out.append({"theme": theme, "capabilities": [
            {"code": c, "name": g.caps[c]["name"], "maps": sorted(where[c]),
             "safety_critical": bool(g.caps[c].get("safety_critical"))} for c in members],
            "closest_pairs": sorted(pairs, key=lambda p: -p["similarity"])[:8]})
    return out


STOP = {"with", "from", "that", "this", "their", "they", "where", "which", "when", "into", "each",
        "other", "used", "uses", "within", "safe", "safely", "local", "required", "requirements",
        "suitable", "provide", "provides", "applicable", "defined", "including"}


# --------------------------------------------------------------- published

def check_published(inv: dict, published: dict) -> list[Finding]:
    """Counts the site shows against the canonical inventory (section 15).
    published: {"maps": n, "capabilities": n, ...} as the build reports them."""
    canon = {"maps": inv["maps"], "map_entries": inv["map_entries"],
             "capabilities": inv["capabilities"],
             "unique_capabilities_in_maps": inv["unique_capabilities_in_maps"],
             "implementations": inv["implementations"]}
    out = []
    for k, v in sorted(published.items()):
        if k in canon and v != canon[k]:
            out.append(Finding("COUNT", "error", f"published {k}", "published statistics are counted "
                               "from the canonical records", f"site shows {v}, records hold {canon[k]}",
                               "count from the export, not a separate counter", f"site stats {k}"))
    return out


# --------------------------------------------------------------------- run

def run(export: dict, tasks: list[dict] | None = None) -> dict:
    g = Graph.from_export(export)
    findings = check_structure(g) + check_text(g) + check_evidence(g) + check_tasks(tasks or [])
    by = collections.Counter((f.check, f.severity) for f in findings)
    return {
        "inventory": inventory(g, tasks),
        "findings": [asdict(f) for f in findings],
        "summary": {"errors": sum(1 for f in findings if f.severity == "error"),
                    "warnings": sum(1 for f in findings if f.severity == "warning"),
                    "gaps": sum(1 for f in findings if f.severity == "gap"),
                    "by_check": {f"{c}/{s}": n for (c, s), n in sorted(by.items())}},
        "consolidation": consolidation(g),
    }
