#!/usr/bin/env python3
"""Entity classification audit (maintainer instruction 2026-12-14, phase 2).

  audit.py --api http://127.0.0.1:8100 --out DIR
  audit.py --export gx.json --library lib.json --projects projects.json --out DIR

Read-only. Applies classes.py to the records and reports conflation,
duplication and broken traceability. Writes DIR/audit.json (every list)
and DIR/audit.md (the summary). Exit status 1 when classes.py names a
record that does not exist.
"""
import argparse
import collections
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402


def get(api, path):
    with urllib.request.urlopen(api.rstrip("/") + path, timeout=300) as r:
        return json.load(r)


def load(a):
    if a.api:
        return (get(a.api, "/graph/export?candidates=true"), get(a.api, "/library/export"),
                get(a.api, "/projects?limit=5000"))
    return tuple(json.load(open(p)) for p in (a.export, a.library, a.projects))


def audit(gx, lib, projects):
    projects = projects.get("projects", projects) if isinstance(projects, dict) else projects
    proj = {p["id"]: p for p in projects}
    caps = {c["code"]: c for c in gx["capabilities"]}
    impls = {i["code"]: i for i in gx["implementations"]}
    by_cap = collections.defaultdict(list)
    for i in impls.values():
        by_cap[i["capability"]].append(i)
    maps = [(n, n["map"]) for n in gx["needs"] if n.get("map")]
    in_maps = collections.defaultdict(list)
    for n, m in maps:
        for node in m.get("nodes") or []:
            in_maps[node["capability"]].append(m["key"])

    # classes.py must name records that exist
    missing = []
    for name in ("RENAME", "TECHNOLOGY", "COMPOSITE", "ROUTE", "TOOL", "ORPHAN_HOME"):
        for code, val in getattr(K, name).items():
            refs = [code] + (val if isinstance(val, list) else [])
            missing += [f"{name}: {r}" for r in refs if r not in caps]
    for code in list(K.IMPL_KNOWLEDGE) + K.IMPL_TOOL + list(K.IMPL_MISSING_PROJECT) + \
            list(K.IMPL_BETTER_PROJECT) + [c for pair in K.IMPL_DUPLICATES for c in pair]:
        if code not in impls:
            missing.append(f"implementation {code}")
    pids = (list(K.PROJECT_SOURCE) + list(K.PROJECT_ORGANISATION) + list(K.PROJECT_METHOD) +
            list(K.PROJECT_COLLECTION) + K.PROJECT_TOOL + list(K.IMPL_MISSING_PROJECT.values()) +
            list(K.IMPL_BETTER_PROJECT.values()) +
            [i for g in K.PROJECT_DUPLICATES for i in g["ids"] + g.get("related", [])])
    missing += [f"project {p}" for p in pids if p not in proj]

    # hierarchy: AC record kinds against the instruction's levels
    tracks = collections.Counter(c.get("track") for c in gx["categories"])
    used_cats = {n["category_id"] for n in gx["needs"]}
    hierarchy = [
        {"level": "Need", "ac": "need category, track 'need' (Maslow)", "count": tracks.get("need", 0)},
        {"level": "Enabling domain", "ac": "need category, track 'enabler'", "count": tracks.get("enabler", 0)},
        {"level": "Capability map", "ac": "need record with a map (key CM-*); the API and site call it a need",
         "count": len(maps), "note": f"{len(gx['needs']) - len(maps)} need record without a map"},
        {"level": "Capability", "ac": "capability", "count": len(caps)},
        {"level": "Technology", "ac": "implementation without a catalogue project; a route names the access",
         "count": sum(1 for i in impls.values() if not i.get("project_id"))},
        {"level": "Engineering project", "ac": "implementation with a catalogue project; catalogue project; AC engineering pack",
         "count": sum(1 for i in impls.values() if i.get("project_id"))},
    ]

    # capabilities
    def cls(code):
        if code in K.TECHNOLOGY:
            return "technology"
        if code in K.COMPOSITE:
            return "composite"
        if code in K.ROUTE:
            return "route"
        if code in K.TOOL:
            return "tool"
        if code in K.RENAME:
            return "rename"
        return "capability"
    cap_rows = []
    for code, c in sorted(caps.items()):
        k = cls(code)
        row = {"code": code, "name": c["name"], "status": c["status"], "class": k,
               "maps": in_maps.get(code, []), "implementations": len(by_cap.get(code, [])),
               "safety_critical": c.get("safety_critical")}
        if k == "rename":
            row["proposed_name"] = K.RENAME[code]
        elif k == "technology":
            row["provides"] = K.TECHNOLOGY[code]
            if code in K.TECHNOLOGY_NOTE:
                row["note"] = K.TECHNOLOGY_NOTE[code]
            if code in K.RENAME:
                row["proposed_name"] = K.RENAME[code]
        elif k == "composite":
            row["overlaps"] = K.COMPOSITE[code]
        elif k == "route":
            row["proposed"] = K.ROUTE[code]
        elif k == "tool":
            row["note"] = K.TOOL[code]
        if not row["maps"]:
            row["orphan_home"] = K.ORPHAN_HOME.get(code, "")
        cap_rows.append(row)
    by_class = collections.Counter(r["class"] for r in cap_rows)

    # map nodes that are not functional capabilities
    approved_maps = {m["key"] for n, m in maps if n["status"] == "approved"}
    map_rows = []
    for n, m in maps:
        bad = [{"node": node["key"], "capability": node["capability"],
                "class": cls(node["capability"]), "optional": node.get("optional")}
               for node in m.get("nodes") or [] if cls(node["capability"]) != "capability"]
        map_rows.append({"map": m["key"], "status": n["status"], "nodes": len(m.get("nodes") or []),
                         "not_functional": bad})

    # routes against implementations
    routes = [(code, r) for code, c in caps.items() for r in c.get("routes") or []]
    access = collections.Counter(r.get("access") for _, r in routes)
    named = [(code, r["implementation"]) for code, r in routes if r.get("implementation")]
    cross = [(code, impl) for code, impl in named if impl in impls and impls[impl]["capability"] != code]
    on_route = {impl for _, impl in named}
    no_route = [i["code"] for i in impls.values() if i["code"] not in on_route]
    packs = sorted({r["pack"] for _, r in routes if r.get("pack")})
    caps_without_routes = sorted(code for code, c in caps.items() if not c.get("routes"))

    # implementations
    def icls(i):
        if i["code"] in K.IMPL_KNOWLEDGE:
            return "knowledge"
        if i["code"] in K.IMPL_TOOL:
            return "tool"
        if i.get("project_id"):
            return "design"
        if i.get("pathway") == "purchase":
            return "commercial"
        return "technology"
    impl_class = {code: icls(i) for code, i in impls.items()}
    collection_refs = [{"implementation": c, "project": i["project_id"],
                        "collection": K.IMPL_COLLECTION_PROJECT[i["project_id"]],
                        "better": K.IMPL_BETTER_PROJECT.get(c)}
                       for c, i in sorted(impls.items()) if i.get("project_id") in K.IMPL_COLLECTION_PROJECT]
    same_name = collections.defaultdict(list)
    for i in impls.values():
        same_name[re.sub(r"\W+", " ", re.sub(r"\(.*?\)", "", i["name"].lower())).strip()].append(i["code"])
    name_dups = [v for v in same_name.values() if len(v) > 1]

    # projects
    linked = collections.defaultdict(list)
    for i in impls.values():
        if i.get("project_id"):
            linked[i["project_id"]].append(i["code"])

    def pcls(pid):
        for name, d in (("source", K.PROJECT_SOURCE), ("organisation", K.PROJECT_ORGANISATION),
                        ("method", K.PROJECT_METHOD), ("collection", K.PROJECT_COLLECTION)):
            if pid in d:
                return name
        if pid in K.PROJECT_TOOL:
            return "tool"
        return "design or software"
    proj_rows = [{"id": p["id"], "name": p["name"], "status": p["status"], "domain": p.get("domain"),
                  "class": pcls(p["id"]), "implementations": linked.get(p["id"], [])}
                 for p in sorted(projects, key=lambda p: p["id"])]
    live = [r for r in proj_rows if r["status"] != "merged"]
    proj_class = collections.Counter(r["class"] for r in live)
    untraced = collections.Counter(r["status"] for r in live
                                   if r["class"] == "design or software" and not r["implementations"])

    # library
    recs = lib["records"]
    lib_rows = {}
    for sec, level in K.LIBRARY_LEVEL.items():
        rows = recs.get(sec, [])
        st = collections.Counter((x.get("payload") or {}).get("mapping_status") for x in rows)
        lk = collections.Counter(f"{l.get('target_type')}:{l.get('status')}" for x in rows
                                 for l in x.get("links") or [])
        lib_rows[sec] = {"count": len(rows), "level": level, "mapping_status": dict(st), "links": dict(lk)}
    cap_targets = collections.Counter()
    for x in recs.get("capabilities", []):
        for l in x.get("links") or []:
            if l.get("target_type") == "capability" and l.get("status") == "confirmed":
                cap_targets[cls(l.get("target_code"))] += 1

    return {
        "graph_revision": gx["graph_revision"],
        "missing": missing,
        "hierarchy": hierarchy,
        "categories_without_map": sorted(c["name"] for c in gx["categories"] if c["id"] not in used_cats),
        "capabilities": {"by_class": dict(by_class), "approved": sum(1 for r in cap_rows if r["status"] == "approved"),
                         "in_several_maps": {r["code"]: r["maps"] for r in cap_rows if len(r["maps"]) > 1},
                         "in_no_map": [r["code"] for r in cap_rows if not r["maps"]],
                         "rows": cap_rows},
        "maps": {"approved": sorted(approved_maps), "rows": map_rows},
        "routes": {"count": len(routes), "access": dict(access), "naming_an_implementation": len(named),
                   "naming_another_capabilitys_implementation": cross, "packs": packs,
                   "capabilities_without_routes": caps_without_routes,
                   "implementations_on_no_route": len(no_route)},
        "implementations": {"by_class": dict(collections.Counter(impl_class.values())),
                            "class": impl_class, "duplicates": K.IMPL_DUPLICATES, "same_name": name_dups,
                            "collection_project": collection_refs,
                            "missing_project": K.IMPL_MISSING_PROJECT,
                            "knowledge": K.IMPL_KNOWLEDGE, "tools": K.IMPL_TOOL},
        "projects": {"count": len(projects), "merged": len(projects) - len(live), "by_class": dict(proj_class),
                     "design_or_software_with_no_implementation": dict(untraced),
                     "duplicates": K.PROJECT_DUPLICATES, "rows": proj_rows},
        "library": {"sections": lib_rows, "capability_links_by_target_class": dict(cap_targets)},
    }


def md(r):
    caps = {c["code"]: c for c in r["capabilities"]["rows"]}
    L = [f"# Entity classification audit, graph revision {r['graph_revision']}", "",
         "Read-only. Proposals from `classes.py`, applied to the live records by `audit.py`. "
         "Written by Claude Code; not an independent review.", "",
         "## Hierarchy", "", "| Level | AC record | Count |", "|---|---|---|"]
    for h in r["hierarchy"]:
        L.append(f"| {h['level']} | {h['ac']} | {h['count']}{' (' + h['note'] + ')' if h.get('note') else ''} |")
    L += ["", f"Needs and domains with no capability map ({len(r['categories_without_map'])}): " +
          ", ".join(r["categories_without_map"]) + "."]
    c = r["capabilities"]
    L += ["", "## Capabilities", "",
          f"{sum(c['by_class'].values())} records: " + ", ".join(f"{k} {v}" for k, v in sorted(c["by_class"].items())) +
          f". {c['approved']} approved. In several maps: " +
          ", ".join(f"{k} ({', '.join(v)})" for k, v in c["in_several_maps"].items()) +
          f". In no map: {len(c['in_no_map'])}.", "",
          "### Technologies recorded as capabilities", "",
          "| Record | Status | Maps | Technology of | Note |", "|---|---|---|---|---|"]
    for x in c["rows"]:
        if x["class"] == "technology":
            L.append(f"| {x['code']} ({x['name']}) | {x['status']} | {', '.join(x['maps']) or '-'} | "
                     f"{', '.join(x['provides']) or 'no functional capability yet'} | {x.get('note', '')} |")
    L += ["", "### Composites: one record bundling the functions of others", "",
          "| Record | Status | Maps | Overlaps |", "|---|---|---|---|"]
    for x in c["rows"]:
        if x["class"] == "composite":
            L.append(f"| {x['code']} ({x['name']}) | {x['status']} | {', '.join(x['maps']) or '-'} | {', '.join(x['overlaps'])} |")
    L += ["", "### Routes recorded as capabilities", "", "| Record | Status | Maps | Proposed |", "|---|---|---|---|"]
    for x in c["rows"]:
        if x["class"] == "route":
            L.append(f"| {x['code']} ({x['name']}) | {x['status']} | {', '.join(x['maps'])} | {x['proposed']} |")
    L += ["", "### Functional, but named after a technology (rename only, scope unchanged)", "",
          "| Record | Status | Maps | Proposed name |", "|---|---|---|---|"]
    for x in c["rows"]:
        if x["class"] == "rename":
            L.append(f"| {x['code']} ({x['name']}) | {x['status']} | {', '.join(x['maps']) or '-'} | {x['proposed_name']} |")
    L += ["", "### In no map", "", "| Record | Class | Would serve |", "|---|---|---|"]
    for code in c["in_no_map"]:
        x = caps[code]
        L.append(f"| {code} | {x['class']} | {x.get('orphan_home', '')} |")
    L += ["", "## Map nodes that are not functional capabilities", "",
          "| Map | Status | Nodes | Not functional |", "|---|---|---|---|"]
    for m in r["maps"]["rows"]:
        if m["not_functional"]:
            L.append(f"| {m['map']} | {m['status']} | {m['nodes']} | " +
                     ", ".join(f"{b['node']} {b['capability']} ({b['class']})" for b in m["not_functional"]) + " |")
    clean = [m["map"] for m in r["maps"]["rows"] if not m["not_functional"]]
    L += ["", f"Every node functional: {', '.join(clean)}.", ""]
    ro = r["routes"]
    L += ["## Routes and technologies", "",
          f"{ro['count']} routes ({', '.join(f'{k} {v}' for k, v in sorted(ro['access'].items(), key=lambda kv: -kv[1]))}). "
          f"{ro['naming_an_implementation']} name an implementation, "
          f"{len(ro['naming_another_capabilitys_implementation'])} of them another capability's; "
          f"{ro['implementations_on_no_route']} implementations are on no route. Packs on routes: {', '.join(ro['packs'])}. "
          f"{len(ro['capabilities_without_routes'])} capabilities have no routes.", ""]
    im = r["implementations"]
    L += ["## Implementations", "",
          f"{sum(im['by_class'].values())}: " + ", ".join(f"{k} {v}" for k, v in sorted(im["by_class"].items())) + ".", "",
          "- Same technology under two capabilities: " + "; ".join(" and ".join(p) for p in im["duplicates"]) + ".",
          "- Pointing at a collection, not the design: " +
          "; ".join(f"{x['implementation']} (project {x['project']}{', use ' + str(x['better']) if x['better'] else ''})"
                    for x in im["collection_project"]) + ".",
          "- No project although the catalogue holds one: " +
          ", ".join(f"{k} ({v})" for k, v in im["missing_project"].items()) + ".",
          "- Knowledge sources recorded as technologies: " + ", ".join(im["knowledge"]) + ".",
          "- Design and analysis software recorded as technologies: " + ", ".join(im["tools"]) + ".", ""]
    p = r["projects"]
    L += ["## Catalogue projects", "",
          f"{p['count']} records, {p['merged']} merged. Of the rest: " +
          ", ".join(f"{k} {v}" for k, v in sorted(p["by_class"].items(), key=lambda kv: -kv[1])) + ". "
          "Designs and software with no implementation, so no route to a capability: " +
          ", ".join(f"{k} {v}" for k, v in sorted(p["design_or_software_with_no_implementation"].items())) + ".", "",
          "| Duplicate group | Projects | Related |", "|---|---|---|"]
    for g in p["duplicates"]:
        L.append(f"| {g['what']}{' (probable)' if g.get('probable') else ''} | {', '.join(map(str, g['ids']))} | "
                 f"{', '.join(map(str, g.get('related', [])))} |")
    rows = {x["id"]: x for x in p["rows"]}
    for k, title in (("source", "Sources, archives and libraries"), ("organisation", "Organisations"),
                     ("method", "Generic methods (technologies)"), ("collection", "Collections")):
        ids = [x for x in rows.values() if x["class"] == k and x["status"] != "merged"]
        L += ["", f"{title} recorded as projects ({len(ids)}): " +
              "; ".join(f"{x['id']} {x['name']} [{x['status']}]" for x in ids) + "."]
    lb = r["library"]
    L += ["", "## Means-of-production library", "", "| Section | Records | Level | Mapping status | Links |", "|---|---|---|---|---|"]
    for sec, x in lb["sections"].items():
        L.append(f"| {sec} | {x['count']} | {x['level']} | "
                 f"{', '.join(f'{k}: {v}' for k, v in x['mapping_status'].items() if k) or '-'} | "
                 f"{', '.join(f'{k} {v}' for k, v in x['links'].items()) or '-'} |")
    L += ["", "Confirmed library CAP links by the class of the graph capability they point at: " +
          ", ".join(f"{k} {v}" for k, v in lb["capability_links_by_target_class"].items()) + ".", ""]
    if r["missing"]:
        L += ["## classes.py names records that do not exist", ""] + [f"- {m}" for m in r["missing"]]
    return "\n".join(L) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--api")
    p.add_argument("--export")
    p.add_argument("--library")
    p.add_argument("--projects")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    r = audit(*load(a))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "audit.json"), "w") as f:
        json.dump(r, f, indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "audit.md"), "w") as f:
        f.write(md(r))
    print(f"revision {r['graph_revision']}: capabilities {r['capabilities']['by_class']}, "
          f"projects {r['projects']['by_class']}, missing {len(r['missing'])}")
    return 1 if r["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
