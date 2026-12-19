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
import html
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app"))
from acceptance import (APPROVALS, LEVEL_FIELDS, LEVELS, STATES, VALUE_STATES,  # noqa: E402,F401
                        evaluate_level, leaves, mandatory, sets_named)

DEP_KINDS = ("requires", "benefits-from", "feedback")
DEP_PHASES = ("", "establishment", "construction", "operating", "maintenance", "consumable",
              "regulatory", "competency", "emergency")
SITE_WORDS = re.compile(r"\bproving ground\b|\bthe site\b(?! profile)|\bon site\b|\bbarns?\b|\bestonian?\b", re.I)
#: Needs left without a map on purpose, and why (maintainer decisions).
DEFERRED_SCOPE = {
    "household-health-and-home-safety":
        "Deferred capability-map scope gap (maintainer, closeout of the map QA release, "
        "2026-12-13): no map is made in this release."}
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
    """Capability codes an expression names (acceptance.leaves as a set)."""
    return set(leaves(expr))


def mandatory_refs(expr: Any) -> set[str]:
    return mandatory(expr)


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
        if d.get("phase", "") not in DEP_PHASES:
            add(Finding("DEPPHASE", "error", rec, f"phase is one of {DEP_PHASES[1:]} or unstated",
                        f"phase {d.get('phase')!r}", "use a defined phase", "dependencies[].phase"))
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
    sets = mp.get("sets") or {}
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
        for s in sets_named(r.get("expr")):
            if s not in sets:
                add(Finding("PERSET", "error", f"{rec}: per {s}", "a PER ranges over a set the map defines",
                            f"no set {s!r}", "define the set's members", f"needs[{need['code']}].map.sets"))
                continue
            for x in sets[s].get("members") or []:
                if not any(x in (n.get("covers") or {}).get(s, []) for n in nodes):
                    add(Finding("PERGAP", "gap", f"{rec}: per {s}: {x}",
                                "every member of a PER set has a capability that covers it",
                                f"no node covers {x!r}", "name the capability that covers it, or "
                                "record the gap as research", f"needs[{need['code']}].map.nodes[].covers"))
    for n in nodes:
        for s, members in (n.get("covers") or {}).items():
            if s not in sets:
                add(Finding("COVERS", "error", f"{key} node {n.get('key')}", "coverage names a defined set",
                            f"covers unknown set {s!r}", "fix the set name", f"needs[{need['code']}].map.nodes[].covers"))
                continue
            for x in members:
                if x not in (sets[s].get("members") or []):
                    add(Finding("COVERS", "error", f"{key} node {n.get('key')}",
                                "coverage names members of the set", f"{x!r} is not in {s!r}",
                                "fix the member", f"needs[{need['code']}].map.nodes[].covers"))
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
    # Levels build on each other: what a lower level requires outright, a
    # higher one requires too (anywhere in its rule, PER and IF included).
    order = [lv for lv in LEVELS if by_level.get(lv)]
    for lo, hi in zip(order, order[1:]):
        try:
            dropped = (mandatory_refs(by_level[lo][0].get("expr"))
                       - rule_refs(by_level[hi][0].get("expr")))
        except ValueError:
            continue
        if dropped:
            add(Finding("LEVELORDER", "warning", f"{key} {hi}",
                        "a higher level keeps what a lower level requires",
                        f"{lo} requires {', '.join(sorted(dropped))}; {hi} does not",
                        f"add it to the {hi} gate, or state why the {hi} level drops it",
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
    text = " ".join([*(str(mp.get(f) or "") for f in ("geography", "boundary", "assumptions",
                                                       "bottlenecks", "users", "primary")),
                     *(str(need.get(f"{lv}_threshold") or "") for lv in LEVELS),
                     *(str(((mp.get("thresholds") or {}).get(lv) or {}).get("outcome") or "")
                       for lv in LEVELS)])
    hit = SITE_WORDS.search(text)
    if hit:
        add(Finding("SITE", "warning", f"{key}", "universal map fields hold no site or national "
                    "description; site facts live in the site profile, national rules in the "
                    "level's jurisdiction", f"site-specific text in the map: {hit.group(0)!r}",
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
        high = max((int(x) for x in re.findall(r"E(\d)", str(claimed or ""))), default=None)
        want = ("unverified" if not supported
                else "claim exceeds support" if high is not None and high > int(supported[1:])
                else "supported")
        if claimed and em.get("state") != want:
            out.append(Finding("EVCLAIM", "gap", f"implementation {i['code']}",
                               "a maturity claim no assessment supports is marked as such",
                               f"claimed {claimed}, supported {supported or 'none'}, "
                               f"marked {em.get('state') or 'nothing'}",
                               f"mark it {want}; only the supported level counts",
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
    shared = collections.Counter(str((t.get("detail") or {}).get("evidence") or "").strip()
                                 for t in tasks if t.get("kind") == "capability-gap")
    for t in tasks:
        if not str(t.get("key", "")).startswith("map:"):
            continue
        d = t.get("detail") or {}
        missing = [v for k, v in need.items() if not str(d.get(k) or "").strip()]
        if missing:
            out.append(Finding("TASK", "warning", f"task {t['key']}", "a research task is bounded",
                               "missing " + ", ".join(missing), "complete the task or retire it",
                               "library/tasks[].detail"))
        if t.get("kind") != "capability-gap" or t.get("status", "open") != "open":
            continue
        ev = str(d.get("evidence") or "").strip()
        if not ev:
            out.append(Finding("TASKEV", "gap", f"task {t['key']}",
                               "a research task states what evidence answers it",
                               "no evidence requirement", "state the evidence required",
                               "library/tasks[].detail.evidence"))
        elif d.get("evidence_generic") or shared[ev] > 1:
            # Research admission (library.research_due) refuses these.
            out.append(Finding("TASKEV", "gap", f"task {t['key']}",
                               "a research task states evidence requirements of its own before it runs",
                               "generic evidence requirements: not admitted for research",
                               "write the task's own evidence requirements before research opens",
                               "library/tasks[].detail.evidence"))
    return out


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


def handover(g: Graph, tasks: list[dict]) -> dict:
    """What the capability architecture hands to consolidation (stage 1):
    routes not yet tied to the designs AC holds, knowledge held twice, the
    open research gaps, research that names a particular site, and the
    needs deliberately left without a map."""
    by_cap = collections.defaultdict(list)
    for i in g.impls.values():
        by_cap[i.get("capability")].append(i["code"])
    unlinked = []
    for code, c in sorted(g.caps.items()):
        linked = {r.get("implementation") for r in c.get("routes") or []} - {None, ""}
        spare = sorted(set(by_cap.get(code, [])) - linked)
        if spare:
            unlinked.append({"capability": code, "routes": [r.get("name") for r in c.get("routes") or []],
                             "designs_on_no_route": spare})
    where = collections.defaultdict(set)
    for m in g.maps:
        for n in m["map"].get("nodes") or []:
            where[n["capability"]].add(m["map"]["key"])
    names = collections.defaultdict(list)
    for i in g.impls.values():
        names[re.sub(r"\W+", " ", (i.get("name") or "").lower()).strip()].append(i["code"])
    map_tasks = [t for t in tasks if str(t.get("key", "")).startswith("map:")
                 and t.get("status", "open") == "open"]
    ev = collections.Counter(str((t.get("detail") or {}).get("evidence") or "").strip()
                             for t in tasks if t.get("kind") == "capability-gap")
    def generic(t):
        d = t.get("detail") or {}
        e = str(d.get("evidence") or "").strip()
        return bool(d.get("evidence_generic")) or (bool(e) and ev[e] > 1)
    unknown_values = sum(1 for m in g.maps for t in (m["map"].get("thresholds") or {}).values()
                         for k in ("capacity", "criteria", "reliability")
                         for v in t.get(k) or [] if v.get("state") == "unknown")
    site_tasks = []
    for t in map_tasks:
        d = t.get("detail") or {}
        text = " ".join(str(x) for x in (t.get("title"), d.get("question"), d.get("inputs")))
        hit = SITE_WORDS.search(text)
        if hit:
            site_tasks.append({"key": t["key"], "names": hit.group(0), "question": d.get("question") or t.get("title")})
    return {
        "route_implementation_integration": {
            "routes": sum(len(c.get("routes") or []) for c in g.caps.values()),
            "routes_to_a_design": sum(1 for c in g.caps.values() for r in c.get("routes") or []
                                      if r.get("implementation")),
            "capabilities_with_designs_on_no_route": unlinked},
        "duplicate_knowledge": {
            "capabilities_in_several_maps": {c: sorted(k) for c, k in sorted(where.items()) if len(k) > 1},
            "designs_with_the_same_name": {n: sorted(c) for n, c in sorted(names.items()) if len(c) > 1}},
        "research_gaps": {
            "map_tasks_open": len(map_tasks),
            "held": sum(1 for t in map_tasks if (t.get("detail") or {}).get("held")),
            "generic_evidence_requirements": sum(1 for t in map_tasks if generic(t)),
            "field_work": sum(1 for t in map_tasks if t.get("kind") == "field-work"),
            "unknown_level_values": unknown_values,
            "unverified_maturity_claims": sum(1 for i in g.impls.values()
                                              if not (i.get("evidence_maturity") or {}).get("supported"))},
        "site_specific_research": site_tasks,
        "deferred_scope": [{"need": n["code"], "name": n.get("name"),
                            "decision": DEFERRED_SCOPE.get(n["code"], "")}
                           for n in g.needs if not n.get("map")],
    }


def check_scope(g: Graph) -> list[Finding]:
    """A need without a map is a recorded decision, not an oversight."""
    return [Finding("NOMAP", "gap", f"need {n['code']}", "every need has a map or a recorded deferral",
                    "no map and no deferral", "make the map, or record the deferral", "needs[]")
            for n in g.needs if not n.get("map") and n["code"] not in DEFERRED_SCOPE]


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

def check_research_refs(g: Graph, tasks: list[dict]) -> list[Finding]:
    """Every research reference in a map names a task that exists (section 13)."""
    keys = {t.get("key") for t in tasks}
    out = []
    for m in g.maps:
        key = m["map"].get("key") or m["code"]
        for lv, d in (m["map"].get("thresholds") or {}).items():
            for kind in ("capacity", "criteria", "reliability", "unknowns"):
                for v in d.get(kind) or []:
                    r = v.get("research")
                    if r and r not in keys:
                        out.append(Finding("RESREF", "error", f"{key} {lv} {kind}: {r}",
                                           "a research reference names an existing task", "no such task",
                                           "open the task or correct the reference",
                                           f"needs[{m['code']}].map.thresholds.{lv}.{kind}"))
    return out


def _bare(x: Any) -> Any:
    """A value as stored, for comparison: absent, null, {} and [] alike; numbers as floats."""
    if isinstance(x, dict):
        x = {k: _bare(y) for k, y in x.items()}
        return {k: y for k, y in x.items() if y not in (None, {}, [])} or None
    if isinstance(x, list):
        return [_bare(y) for y in x] or None
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return float(x)
    return x


def _published_map(need: dict) -> dict:
    """The parts of a map its published JSON must carry unchanged."""
    m = need["map"]
    return {"status": need.get("status"), "acceptance": need.get("acceptance"),
            "site_profile": m.get("site_profile") or "",
            "nodes": [{k: n.get(k) for k in ("key", "capability", "optional", "covers")}
                      for n in m.get("nodes") or []],
            "rules": [{"level": r.get("level"), "expr": r.get("expr")} for r in m.get("rules") or []],
            "sets": {s: v.get("members") for s, v in (m.get("sets") or {}).items()},
            "thresholds": {lv: {k: t.get(k) for k in (*LEVEL_FIELDS, "reliability", "jurisdiction")}
                           for lv, t in (m.get("thresholds") or {}).items()}}


def check_site(g: Graph, pages: dict[str, str | None]) -> list[Finding]:
    """The published site against the canonical records (section 15): the map
    index and each map's JSON and page. Since the presentation simplification
    of 2026-12-18 the map index is the needs page, which lists each need's
    maps at their full views. pages maps a path (needs.html,
    capabilities-<code>.json, ...) to its text, or None where the site does
    not serve it."""
    out = []
    listed = set(re.findall(r'href="capabilities-([a-z0-9-]+)\.html"', pages.get("needs.html") or ""))
    codes = {m["code"] for m in g.maps}
    if listed != codes:
        out.append(Finding("PUBINDEX", "error", "published needs.html",
                           "the needs page lists every map and nothing else",
                           f"missing {sorted(codes - listed)}, extra {sorted(listed - codes)}",
                           "rebuild the site from the export", "needs.html"))
    for m in g.maps:
        path = f"capabilities-{m['code']}.json"
        text = pages.get(path)
        if text is None:
            out.append(Finding("PUBMISSING", "error", f"published {path}", "every map is published",
                               "not served", "rebuild and publish the site", path))
            continue
        try:
            pub = json.loads(text)
            want, got = _published_map(m), _published_map({**pub, "map": pub})
            differ = [k for k in want if json.dumps(_bare(want[k]), sort_keys=True)
                      != json.dumps(_bare(got[k]), sort_keys=True)]
        except (ValueError, TypeError, AttributeError) as exc:
            differ = [f"unreadable ({exc})"]
        if differ:
            out.append(Finding("PUBMAP", "error", f"published {path}",
                               "a published map is generated from its canonical record",
                               "differs in " + ", ".join(differ), "rebuild and publish the site", path))
        page = pages.get(f"capabilities-{m['code']}.html")
        if page is None:
            continue
        wrong = []
        if ("<b>Candidate map.</b>" in page) != (m.get("status") == "candidate"):
            wrong.append(f"status (record {m.get('status')})")
        for lv, state in (m.get("acceptance") or {}).items():
            shown = re.search(rf'id="level-{lv}">[^<]*<span class="astate[^"]*">([^<]*)</span>', page)
            if shown:
                ok = html.unescape(shown.group(1)) == state
            else:
                # Editorial redevelopment, section 6: "acceptance criteria defined" gives way
                # to the outcome the level requires; the level itself is still shown.
                ok = state == "acceptance criteria defined" and f'id="level-{lv}"' in page
            if not ok:
                wrong.append(f"{lv} acceptance (record {state!r})")
        nodes = m["map"].get("nodes") or []
        req = sum(1 for n in nodes if not n.get("optional"))
        if f"{req} required, {len(nodes) - req} optional" not in page:
            wrong.append("capability counts")
        if wrong:
            out.append(Finding("PUBHTML", "error", f"published capabilities-{m['code']}.html",
                               "a map page shows its record's status, acceptance states and counts",
                               "differs in " + ", ".join(wrong), "rebuild and publish the site",
                               f"capabilities-{m['code']}.html"))
    return out


def research_register(g: Graph, tasks: list[dict]) -> list[dict]:
    """The research readiness register (D7), read from the task queue: each
    map task with its question, what it waits on, what it delivers and the
    map values and unknowns it resolves (none: nothing in a map cites it)."""
    resolves: dict[str, list[str]] = collections.defaultdict(list)
    for m in g.maps:
        key = m["map"].get("key") or m["code"]
        for lv, d in (m["map"].get("thresholds") or {}).items():
            for kind in ("capacity", "criteria", "reliability", "unknowns"):
                for v in d.get(kind) or []:
                    if v.get("research"):
                        sig = f" ({v['significance']})" if v.get("significance") else ""
                        resolves[v["research"]].append(
                            f"{key} {lv} {kind}: {v.get('question') or v.get('metric') or ''}{sig}")
    out = []
    for t in tasks:
        k = str(t.get("key") or "")
        if not k.startswith("map:"):
            continue
        d = t.get("detail") or {}
        out.append({"key": k, "map": d.get("map", ""), "nodes": d.get("node", ""),
                    "status": t.get("status", ""), "held": d.get("held", ""),
                    "question": d.get("question") or t.get("title", ""),
                    "decision": d.get("decision", ""), "deliverable": d.get("deliverable", ""),
                    "depends_on": d.get("depends_on") or [], "resolves": resolves.get(k, [])})
    return sorted(out, key=lambda r: r["key"])


def close_out(baseline: list[dict], current: list[dict], evidence: str) -> list[dict]:
    """The non-conformance register (D3): every finding of the baseline and
    of this run, closed where this run no longer reports it."""
    now = {f["id"] for f in current}
    seen = {f["id"] for f in baseline}
    return ([{**f, "status": "open" if f["id"] in now else "closed",
              "verification": "" if f["id"] in now else evidence} for f in baseline]
            + [{**f, "status": "open", "verification": ""} for f in current if f["id"] not in seen])


def run(export: dict, tasks: list[dict] | None = None, closed: list[dict] | None = None) -> dict:
    """tasks: the open research tasks; closed: the done and dismissed ones, which a
    research reference may still name (a dismissed task's value is set where the map
    is applied, maintainer decision 2026-12-15)."""
    g = Graph.from_export(export)
    findings = (check_structure(g) + check_text(g) + check_evidence(g) + check_tasks(tasks or [])
                + check_scope(g))
    if tasks:
        findings += check_research_refs(g, tasks + (closed or []))
    by = collections.Counter((f.check, f.severity) for f in findings)
    return {
        "inventory": inventory(g, tasks),
        "findings": [asdict(f) for f in findings],
        "summary": {"errors": sum(1 for f in findings if f.severity == "error"),
                    "warnings": sum(1 for f in findings if f.severity == "warning"),
                    "gaps": sum(1 for f in findings if f.severity == "gap"),
                    "by_check": {f"{c}/{s}": n for (c, s), n in sorted(by.items())}},
        "consolidation": {"overlaps": consolidation(g), **handover(g, tasks or [])},
    }
