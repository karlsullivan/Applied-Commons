"""Manufacturing pathways (maintainer 2026-12-27, Phase 2): which designs can
be built from a starting configuration, in what order, and what each enables.

A design is manufactured with technologies (tools, equipment and processes):
technology_relations of kind manufactured-with. Edges sharing a route are one
way to make it; different routes are alternatives. The unnamed route is the
record's own way and is taken when it can be; otherwise the named route that
needs least. A design that states no
route takes its technology's, and the same for each other kind. A design
that is built provides the technology it realises; an approved design is
preferred as the provider. What a design is composed of (components and
materials) never blocks a build: what neither the start nor a built design
provides is supplied from outside. What it is enabled by is what it needs to
operate, not to be made; what it is maintained with, to keep it working.
"""
from __future__ import annotations

from typing import Any

#: Generic starting configurations (maintainer 2026-12-27): each adds
#: technologies to the one it extends. Materials are not listed: they never
#: block a build. No configuration describes a particular site.
STARTS: dict[str, dict[str, Any]] = {
    "basic": {
        "label": "Basic", "extends": None,
        "resources": "Hand tools and readily available materials",
        "technologies": ["ws-hand-measuring-layout", "ws-hand-metalworking", "ws-mechanics-hand-tools",
                         "ws-wood-joinery-adhesives", "ws-wood-finishing", "ws-edge-tool-sharpening",
                         "ws-saw-sharpening", "ws-threaded-fastening"]},
    "powered": {
        "label": "Powered", "extends": "basic",
        "resources": "Portable power tools and electricity",
        "technologies": ["wood-hand-and-power-tools", "ws-abrasive-cutting-grinding", "ws-soldering-rework"]},
    "workshop": {
        "label": "Workshop", "extends": "powered",
        "resources": "Stationary woodworking equipment, a compressor and a welder",
        "technologies": ["ws-compressed-air", "ws-mma-welding", "ws-drilling"]},
    "agricultural": {
        "label": "Agricultural", "extends": "workshop",
        "resources": "Workshop equipment, a tractor, farm buildings and standing timber",
        "technologies": ["trac-used-tractor", "timber-motor-manual-felling", "ws-farm-shop-buildings"]},
    "advanced": {
        "label": "Advanced", "extends": "workshop",
        "resources": "Machine tools, CNC and digital fabrication",
        "technologies": ["ws-lathe-manual", "ws-milling", "ws-grinding", "ws-cnc-routing", "ws-cnc-control",
                         "ws-fdm-printing", "ws-laser-cutting", "ws-parametric-cad", "ws-2d-cad",
                         "ws-tig-welding", "fab-commodity-welder"]},
}
KINDS = ("manufactured-with", "composed-of", "enabled-by", "maintained-with")


def start_technologies(name: str) -> list[str] | None:
    """The technologies of a starting configuration, with those it extends."""
    if name not in STARTS:
        return None
    out: list[str] = []
    while name:
        out = STARTS[name]["technologies"] + out
        name = STARTS[name]["extends"]
    return list(dict.fromkeys(out))


def starts() -> list[dict[str, Any]]:
    return [{"key": k, **{f: v[f] for f in ("label", "extends", "resources")},
             "technologies": start_technologies(k)} for k, v in STARTS.items()]


def _load(cur) -> tuple[dict[int, dict], dict[int, dict[str, list]]]:
    cur.execute("SELECT i.id, i.code, i.name, i.kind, i.status, i.technology_id, i.pathway, "
                "i.licence_class, i.safety_critical, c.code AS capability FROM implementations i "
                "JOIN capabilities c ON c.id = i.capability_id WHERE i.status <> 'rejected'")
    nodes = {r["id"]: r for r in cur.fetchall()}
    cur.execute("SELECT technology_id, related_id, kind, route, note, state FROM technology_relations "
                "WHERE status = 'active' AND kind = ANY(%s) ORDER BY id", (list(KINDS),))
    rel: dict[int, dict[str, list]] = {}
    for r in cur.fetchall():
        if r["technology_id"] in nodes and r["related_id"] in nodes:
            rel.setdefault(r["technology_id"], {}).setdefault(r["kind"], []).append(r)
    return nodes, rel


def _routes(node: dict, nodes: dict, rel: dict) -> tuple[dict[str, set], bool]:
    """A record's ways of being made: route -> the technologies it needs; and
    whether they are its technology's (the design states none)."""
    def of(nid):
        out: dict[str, set] = {}
        for r in rel.get(nid, {}).get("manufactured-with", []):
            out.setdefault(r["route"], set()).add(nodes[r["related_id"]]["code"])
        return out
    own = of(node["id"])
    if own or node["kind"] != "design" or not node["technology_id"]:
        return own, False
    return of(node["technology_id"]), True


def _kind(node: dict, kind: str, rel: dict) -> tuple[list, bool]:
    """A record's relations of one kind; a design that states none takes its
    technology's."""
    own = rel.get(node["id"], {}).get(kind, [])
    if own or node["kind"] != "design" or not node["technology_id"]:
        return own, False
    return rel.get(node["technology_id"], {}).get(kind, []), True


def _cycles(graph: dict[str, set]) -> list[list[str]]:
    """Strongly connected groups of more than one, or with a self-loop."""
    index, low, stack, on, out, n = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = n[0]
        n[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(graph.get(v, ())):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            group = []
            while True:
                w = stack.pop()
                on.discard(w)
                group.append(w)
                if w == v:
                    break
            if len(group) > 1 or v in graph.get(v, ()):
                out.append(sorted(group))

    for v in sorted(graph):
        if v not in index:
            visit(v)
    return sorted(out)


def plan(cur, have: list[str]) -> dict[str, Any]:
    """The designs buildable from ``have`` (technology codes), step by step:
    a design is built at the first step where one of its routes needs only
    technologies the start or earlier steps provide."""
    nodes, rel = _load(cur)
    by_code = {n["code"]: n for n in nodes.values()}
    techs = {c for c, n in by_code.items() if n["kind"] == "technology"}
    available = {c: "start" for c in have if c in techs}
    designs = sorted((n for n in nodes.values() if n["kind"] == "design"), key=lambda n: n["code"])
    routes = {d["id"]: _routes(d, nodes, rel) for d in designs}
    realisers: dict[str, list[str]] = {}
    for d in designs:
        if d["technology_id"] in nodes:
            realisers.setdefault(nodes[d["technology_id"]]["code"], []).append(d["code"])
    built: dict[int, dict] = {}
    step = 0
    while True:
        step += 1
        new = []
        for d in designs:
            if d["id"] in built:
                continue
            fit = [(r, need) for r, need in routes[d["id"]][0].items() if need <= available.keys()]
            if fit:
                route, need = min(fit, key=lambda x: (x[0] != "", len(x[1]), x[0]))
                new.append((d, route, need))
        if not new:
            break
        for d, route, need in new:
            built[d["id"]] = {"step": step, "route": route, "uses": {t: available[t] for t in sorted(need)}}
        for d, _, _ in sorted(new, key=lambda x: (x[0]["status"] != "approved", x[0]["code"])):
            t = nodes.get(d["technology_id"], {}).get("code")
            if t and t not in available:
                available[t] = d["code"]

    def needs(nid, kind):
        return [nodes[r["related_id"]]["code"] for r in _kind(nodes[nid], kind, rel)[0]]

    steps: dict[int, list] = {}
    external: dict[str, list[str]] = {}
    for d in designs:
        b = built.get(d["id"])
        if b is None:
            continue
        provides = nodes.get(d["technology_id"], {}).get("code")
        parts = []
        for t in needs(d["id"], "composed-of"):
            parts.append({"technology": t, "supplied_by": available.get(t, "external")})
            if t not in available:
                external.setdefault(t, []).append(d["code"])
        steps.setdefault(b["step"], []).append({
            "code": d["code"], "name": d["name"], "status": d["status"], "capability": d["capability"],
            "technology": provides, "provides": provides if available.get(provides) == d["code"] else None,
            "route": b["route"], "inherited_route": routes[d["id"]][1], "uses": b["uses"], "parts": parts,
            "operates_with": [{"technology": t, "available": t in available} for t in needs(d["id"], "enabled-by")],
            "maintained_with": [{"technology": t, "available": t in available}
                                for t in needs(d["id"], "maintained-with")],
            "safety_critical": d["safety_critical"], "licence_class": d["licence_class"]})
    for items in steps.values():
        for item in items:
            item["enables"] = sorted(
                x["code"] for xs in steps.values() for x in xs
                if item["provides"] and x["uses"].get(item["provides"]) == item["code"])
    unreachable, waits = [], {}
    for d in designs:
        if d["id"] in built or not routes[d["id"]][0]:
            continue
        options = sorted(((need - available.keys(), r) for r, need in routes[d["id"]][0].items()),
                         key=lambda x: (len(x[0]), x[1]))
        missing, route = options[0]
        waits[d["code"]] = {p for m, _ in options for t in m for p in realisers.get(t, [])}
        unreachable.append({"code": d["code"], "name": d["name"], "route": route, "missing": [
            {"technology": t, "provided_by": realisers.get(t, [])} for t in sorted(missing)]})
    return {
        "have": sorted(set(have)), "unknown": sorted(set(have) - techs),
        "steps": [{"step": s, "designs": steps[s]} for s in sorted(steps)],
        "available": dict(sorted(available.items())),
        "unreachable": unreachable,
        "circular": _cycles({k: v & waits.keys() for k, v in waits.items()}),
        "unrecorded": [d["code"] for d in designs if not routes[d["id"]][0]],
        "external": dict(sorted(external.items())),
    }


def of_record(cur, code: str) -> dict[str, Any] | None:
    """What one technology or design needs to be made, to operate and to be
    kept working, what it is made of, and what it enables: the designs and
    technologies made with what it provides, and those it supplies a part to."""
    nodes, rel = _load(cur)
    by_code = {n["code"]: n for n in nodes.values()}
    node = by_code.get(code)
    if node is None or node["kind"] == "reference":
        return None
    realisers: dict[int, list[str]] = {}
    for n in nodes.values():
        if n["kind"] == "design" and n["technology_id"]:
            realisers.setdefault(n["technology_id"], []).append(n["code"])
    routes, inherited = _routes(node, nodes, rel)

    taken = []

    def listed(kind):
        rows, from_technology = _kind(node, kind, rel)
        if from_technology and rows:
            taken.append(kind)
        return [{"technology": nodes[r["related_id"]]["code"], "note": r["note"], "state": r["state"],
                 "designs": sorted(realisers.get(r["related_id"], []))} for r in rows]

    provides = node["id"] if node["kind"] == "technology" else node["technology_id"]
    enables, supplies = set(), set()
    for nid, kinds in rel.items():
        for r in kinds.get("manufactured-with", []):
            if r["related_id"] == provides:
                enables.add(nodes[nid]["code"])
        for r in kinds.get("composed-of", []):
            if r["related_id"] == provides:
                supplies.add(nodes[nid]["code"])
    return {
        "code": node["code"], "kind": node["kind"], "provides": nodes.get(provides, {}).get("code"),
        "routes": {r: [{"technology": t, "designs": sorted(realisers.get(by_code[t]["id"], []))}
                       for t in sorted(need)]
                   for r, need in sorted(routes.items())},
        "inherited_routes": inherited,
        "composed_of": listed("composed-of"), "operates_with": listed("enabled-by"),
        "maintained_with": listed("maintained-with"), "inherited_kinds": taken,
        "enables": sorted(enables - {node["code"]}), "supplies": sorted(supplies - {node["code"]}),
    }
