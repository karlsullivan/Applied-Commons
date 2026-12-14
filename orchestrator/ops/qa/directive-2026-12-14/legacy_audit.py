"""Legacy knowledge audit (directive 2026-12-14, section 7): duplicate
sources, overlapping projects, conflated capabilities and technologies,
redundant modules, repeated research findings and superficial descriptions.
Read-only: it changes nothing. Run as karl on orchestrator-01 (docker for the
database, the API on 127.0.0.1:8100).

    legacy_audit.py OUT/

Writes OUT/legacy-audit.json (every group found) and prints a summary.
Groups are candidates for the maintainer, from text and address matching;
each needs reading before anything is merged."""
import collections
import itertools
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

API = "http://127.0.0.1:8100"
NAMED = ("Canada Plan Service", "Cold Climate Housing", "AirGradient", "OpenEnergyMonitor",
         "OpenMRS", "Ushahidi")


def sql(query: str):
    env = subprocess.run(["docker", "exec", "ac-postgres", "sh", "-c",
                          'echo "$POSTGRES_USER $POSTGRES_DB"'], capture_output=True, text=True,
                         check=True).stdout.split()
    out = subprocess.run(["docker", "exec", "-i", "ac-postgres", "psql", "-U", env[0], "-d", env[1],
                          "-At", "-c", f"SELECT coalesce(json_agg(t), '[]') FROM ({query}) t"],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def url(u) -> str:
    u = str(u or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    u = u.split("#")[0]
    u = re.sub(r"[?&](utm_[a-z]+|ref|source)=[^&]*", "", u)
    return u.rstrip("/")


def plain(t) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(t or "").lower()).strip()


STOP = set("the a an of and or to in for on with by is are be from at as it its this that "
           "can not no which into than more less per use used using".split())


def tokens(t) -> frozenset:
    return frozenset(w for w in plain(t).split() if w not in STOP and len(w) > 2)


def jaccard(a, b) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(API + "/graph/export?candidates=true", timeout=180) as r:
        g = json.loads(r.read().decode())
    projects = sql("SELECT id, code, name, status, summary, source_uris, category_id, "
                   "capability_id, implementation_id, merged_into, project_type FROM projects")
    findings = sql("SELECT id, project_id, question_id, finding, status FROM findings")
    evidence = sql("SELECT id, project_id, source_uri, title FROM evidence")
    sources = sql("SELECT id, key, title, uri, origin, bibliographic->>'alias_of' AS alias_of "
                  "FROM graph_sources")
    modules = sql("SELECT id, code, name, kind, domain, projects, length(spec::text) AS spec_len "
                  "FROM modules")
    lib = sql("SELECT id, entity_type, record_id, name, payload->>'url' AS url, "
              "payload->>'title' AS title FROM library_records WHERE in_latest_import AND "
              "entity_type IN ('sources', 'designs', 'shared_modules', 'capabilities')")
    live = {p["id"]: p for p in projects if p["status"] != "merged"}
    pname = {p["id"]: p["name"] for p in projects}
    report = {}

    # 1. Duplicate sources.
    by_uri = collections.defaultdict(list)
    for s in sources:
        if s["uri"] and not s["alias_of"]:
            by_uri[url(s["uri"])].append(s["key"])
    by_title = collections.defaultdict(list)
    for s in sources:
        if s["title"] and not s["alias_of"]:
            by_title[plain(s["title"])].append(s["key"])
    lib_uri = collections.defaultdict(list)
    for x in lib:
        if x["entity_type"] == "sources" and x["url"]:
            lib_uri[url(x["url"])].append(x["record_id"])
    graph_uris = {url(s["uri"]) for s in sources if s["uri"]}
    ev_dup = collections.defaultdict(list)
    for e in evidence:
        if url(e["source_uri"]):
            ev_dup[(e["project_id"], url(e["source_uri"]))].append(e["id"])
    report["sources"] = {
        "graph_sources_same_address": {u: k for u, k in by_uri.items() if len(k) > 1},
        "graph_sources_same_title": {t: k for t, k in by_title.items() if len(k) > 1 and len(t) > 12},
        "library_sources_same_address": {u: k for u, k in lib_uri.items() if len(k) > 1},
        "library_sources_also_graph_sources": sum(1 for u in lib_uri if u in graph_uris),
        "library_sources": len(lib_uri),
        "evidence_rows_repeated_in_a_project": {f"{p} {u}": ids for (p, u), ids in ev_dup.items()
                                                if len(ids) > 1},
    }

    # 2. Overlapping projects (not merged).
    pn = collections.defaultdict(list)
    pu = collections.defaultdict(list)
    for p in live.values():
        pn[plain(p["name"])].append(p["id"])
        for u in (p["source_uris"] or [])[:1]:
            if url(u).count("/") >= 1:
                pu[url(u)].append(p["id"])
    named = {}
    for n in NAMED:
        key = n.lower()
        named[n] = {
            "projects": [(p["id"], p["name"], p["status"], p["merged_into"]) for p in projects
                         if key in (p["name"] or "").lower()
                         or any(key.replace(" ", "") in url(u).replace("-", "")
                                for u in p["source_uris"] or [])],
            "implementations": [i["code"] for i in g["implementations"]
                                if key in (i["name"] or "").lower()],
            "graph_sources": [s["key"] for s in sources if key in (s["title"] or "").lower()],
            "library": [(x["entity_type"], x["record_id"]) for x in lib
                        if key in (x["name"] or x["title"] or "").lower()],
            "modules": [m["code"] for m in modules if key in (m["name"] or "").lower()],
        }
    report["projects"] = {
        "same_name": {n: ids for n, ids in pn.items() if len(ids) > 1},
        "same_first_address": {u: ids for u, ids in pu.items() if len(ids) > 1},
        "named_candidates": named,
    }

    # 3. Conflated capabilities and technologies.
    caps = [c for c in g["capabilities"] if c["status"] != "rejected"]
    impl_by_cap = collections.Counter(i["capability"] for i in g["implementations"])
    tech_words = re.compile(
        r"\b(snowmobile|tractor|excavator|lorawan|lora|meshtastic|3d[- ]print|cnc|laser|solar|pv|"
        r"wind turbine|biogas|rocket|stove|battery|inverter|arduino|raspberry|esp32|software|app|"
        r"platform|kit|machine|press|kiln|still|pump|drone)\b", re.I)
    onmap = {x["capability"] for n in g["needs"] if n.get("map") for x in n["map"]["nodes"]}
    conflated = []
    for c in caps:
        hits = sorted({m.group(0).lower() for m in tech_words.finditer(c["name"] or "")})
        if hits:
            conflated.append({"code": c["code"], "name": c["name"], "words": hits,
                              "on_map": c["code"] in onmap,
                              "implementations": impl_by_cap.get(c["code"], 0)})
    names = collections.defaultdict(list)
    for i in g["implementations"]:
        names[plain(i["name"])].append((i["code"], i["capability"]))
    cap_like_impls = [i["code"] for i in g["implementations"]
                      if plain(i["name"]) in {plain(c["name"]) for c in caps}]
    report["capabilities"] = {
        "names_naming_a_technology": conflated,
        "implementations_with_one_name": {n: v for n, v in names.items() if len(v) > 1},
        "implementations_named_as_a_capability": cap_like_impls,
        "capabilities_off_map": sorted(c["code"] for c in caps if c["code"] not in onmap),
    }

    # 4. Redundant modules.
    mn = collections.defaultdict(list)
    for m in modules:
        mn[plain(m["name"])].append(m["code"])
    mp = collections.defaultdict(list)
    for m in modules:
        if m["projects"]:
            mp[tuple(sorted(m["projects"]))].append(m["code"])
    report["modules"] = {
        "count": len(modules),
        "same_name": {n: v for n, v in mn.items() if len(v) > 1},
        "same_projects": {str(k): v for k, v in mp.items() if len(v) > 1},
        "no_project": [m["code"] for m in modules if not m["projects"]],
        "on_merged_projects_only": [m["code"] for m in modules if m["projects"] and
                                    all(p not in live for p in m["projects"])],
        "similar_names": sorted(
            (a["code"], b["code"], round(jaccard(tokens(a["name"]), tokens(b["name"])), 2))
            for a, b in itertools.combinations(modules, 2)
            if jaccard(tokens(a["name"]), tokens(b["name"])) >= 0.75 and plain(a["name"]) != plain(b["name"])),
    }

    # 5. Repeated research findings.
    live_f = [f for f in findings if f["status"] != "superseded"]
    exact = collections.defaultdict(list)
    for f in live_f:
        exact[plain(f["finding"])].append((f["id"], f["project_id"]))
    toks = [(f, tokens(f["finding"])) for f in live_f]
    near_same, near_cross = [], []
    for (a, ta), (b, tb) in itertools.combinations(toks, 2):
        if len(ta) < 6 or len(tb) < 6:
            continue
        j = jaccard(ta, tb)
        if j >= 0.55 and plain(a["finding"]) != plain(b["finding"]):
            (near_same if a["project_id"] == b["project_id"] else near_cross).append(
                (a["id"], b["id"], a["project_id"], b["project_id"], round(j, 2)))
    report["findings"] = {
        "live": len(live_f),
        "exact_repeats": {t[:120]: v for t, v in exact.items() if len(v) > 1},
        "near_repeats_same_project": near_same,
        "near_repeats_across_projects": near_cross,
    }

    # 6. Superficial descriptions.
    report["descriptions"] = {
        "capabilities_short_or_no_purpose": [
            (c["code"], len(c["description"] or ""), bool(c.get("purpose")))
            for c in caps if len(c["description"] or "") < 90],
        "implementations_short": [(i["code"], len(i["description"] or ""))
                                  for i in g["implementations"] if i["status"] != "rejected"
                                  and len(i["description"] or "") < 50],
        "projects_short_summary": [(p["id"], p["name"], p["status"], len(p["summary"] or ""))
                                   for p in live.values() if len(p["summary"] or "") < 60],
    }
    (out / "legacy-audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False,
                                                       default=str))
    s = report
    print("sources: graph same address", len(s["sources"]["graph_sources_same_address"]),
          "| same title", len(s["sources"]["graph_sources_same_title"]),
          "| library same address", len(s["sources"]["library_sources_same_address"]),
          "| library sources also graph sources", s["sources"]["library_sources_also_graph_sources"],
          "of", s["sources"]["library_sources"],
          "| evidence repeated in a project", len(s["sources"]["evidence_rows_repeated_in_a_project"]))
    print("projects: same name", len(s["projects"]["same_name"]), "| same first address",
          len(s["projects"]["same_first_address"]))
    for n, v in s["projects"]["named_candidates"].items():
        print("  ", n, {k: len(x) for k, x in v.items()})
    print("capabilities: naming a technology", len(s["capabilities"]["names_naming_a_technology"]),
          "| implementations sharing a name", len(s["capabilities"]["implementations_with_one_name"]),
          "| implementations named as a capability",
          len(s["capabilities"]["implementations_named_as_a_capability"]),
          "| off map", len(s["capabilities"]["capabilities_off_map"]))
    print("modules:", s["modules"]["count"], "| same name", len(s["modules"]["same_name"]),
          "| same projects", len(s["modules"]["same_projects"]), "| no project",
          len(s["modules"]["no_project"]), "| merged projects only",
          len(s["modules"]["on_merged_projects_only"]), "| similar names",
          len(s["modules"]["similar_names"]))
    print("findings:", s["findings"]["live"], "| exact repeats", len(s["findings"]["exact_repeats"]),
          "| near, same project", len(s["findings"]["near_repeats_same_project"]),
          "| near, across projects", len(s["findings"]["near_repeats_across_projects"]))
    print("descriptions: capabilities", len(s["descriptions"]["capabilities_short_or_no_purpose"]),
          "| implementations", len(s["descriptions"]["implementations_short"]),
          "| projects", len(s["descriptions"]["projects_short_summary"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
