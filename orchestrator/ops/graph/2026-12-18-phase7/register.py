"""Closeout phase 7: the consolidated disposition register, rendered from
decisions.py and the live graph export, with the plan apply.py posts.

    register.py EXPORT.json COUNTS.txt OUT/

COUNTS.txt: "implementation|findings" lines, then "record|capability|status|id"
library-link lines. Writes OUT/register.md and OUT/plan.json; exits 1 and
lists the problems if the decisions do not fit the graph."""
import collections
import copy
import json
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decisions as dc  # noqa: E402
import mapops  # noqa: E402

DOMAIN_TRACK = "domain"


def plan(g, counts):
    problems = []
    caps = {c["code"]: c for c in g["capabilities"]}
    retired_codes = {r["code"] for r in g["retired"]}
    impls = {i["code"]: i for i in g["implementations"]}
    cats = {c["name"]: c for c in g["categories"]}
    domains = {n for n, c in cats.items() if c["track"] == DOMAIN_TRACK}
    D = dc.D

    # Every capability has one disposition; nothing else is named.
    for code in caps:
        if code not in D:
            problems.append(f"{code}: no disposition")
    for code in D:
        if code not in caps:
            problems.append(f"{code}: disposition for an unknown capability")
    for code in dc.NEW:
        if code in caps or code in retired_codes or code in impls:
            problems.append(f"new code {code} is taken")

    def retires(code):
        d = D[code]
        return d["d"] in dc.RETIRING or (d["d"] == dc.SPLIT and code not in d["to"])

    retiring = {c for c in D if c in caps and retires(c)}
    active = (set(caps) - retiring) | set(dc.NEW)

    def target(code):
        d = D[code]
        if d["d"] in (dc.MERGE, dc.TECH):
            return d["to"][0]
        if d["d"] == dc.SPLIT:
            return dc.SPLIT_EDGE.get(code, d["to"][0])
        return None

    for code in retiring:
        t = target(code)
        if t is not None and t not in active:
            problems.append(f"{code}: target {t} is not active")
        for t in D[code].get("to", []) + D[code].get("also", []):
            if t not in active:
                problems.append(f"{code}: {t} is not active")

    # Safety-critical content keeps its flag where it goes.
    sc_from = collections.defaultdict(list)
    for code in retiring:
        if caps[code].get("safety_critical"):
            for t in D[code].get("to", []):
                sc_from[t].append(code)
    sc_inherit = {}
    for t, srcs in sc_from.items():
        now = dc.NEW[t]["safety_critical"] if t in dc.NEW else caps[t].get("safety_critical")
        if not now:
            sc_inherit[t] = srcs

    # Implementations: technologies move by MOVE_TECH; designs and references
    # follow their technology.
    final_cap = {}
    for code, i in impls.items():
        if i["status"] == "rejected" or i["kind"] != "technology":
            continue
        final_cap[code] = dc.MOVE_TECH.get(code, i["capability"])
    for code, t in dc.MOVE_TECH.items():
        if code not in impls or impls[code]["kind"] != "technology":
            problems.append(f"move: {code} is not a technology")
        if t not in active:
            problems.append(f"move: {code} to inactive {t}")
    moves = []
    for code, i in impls.items():
        if i["status"] == "rejected":
            continue
        if i["kind"] == "technology":
            new = final_cap[code]
        elif i.get("technology"):
            new = final_cap.get(i["technology"], i["capability"])
        else:
            new = i["capability"]
        if new not in active:
            problems.append(f"implementation {code} ({i['kind']}) left under {new}")
        if new != i["capability"]:
            moves.append({"code": code, "kind": i["kind"], "from": i["capability"], "to": new,
                          "technology": i.get("technology"), "status": i["status"],
                          "reason": "moved" if code in dc.MOVE_TECH else
                          ("follows its technology" if i["capability"] not in retiring
                           and i.get("technology") not in dc.MOVE_TECH else "follows its technology")})
    for code, t in dc.NEW_TECH.items():
        if code in impls:
            problems.append(f"new technology {code} exists")
        if t["capability"] not in active:
            problems.append(f"new technology {code}: inactive {t['capability']}")

    findings_impl = {}
    library = []
    for line in counts.splitlines():
        parts = line.strip().split("|")
        if len(parts) == 2:
            findings_impl[parts[0]] = int(parts[1])
        elif len(parts) == 4:
            library.append({"record": parts[0], "capability": parts[1], "status": parts[2],
                            "id": int(parts[3])})
    findings_cap = collections.Counter()
    for code, n in findings_impl.items():
        if code in impls:
            findings_cap[impls[code]["capability"]] += n

    # Maps.
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    for key in dc.MAPS:
        if key not in needs:
            problems.append(f"map {key} not found")
    maps_after, need_fields = {}, {}
    for key, need in needs.items():
        fields, m = mapops.apply_ops(need, dc.MAPS.get(key, []), problems)
        mapops.check_map(m, active, problems)
        maps_after[key] = m
        need_fields[key] = fields
    placed = collections.defaultdict(list)
    for key, m in maps_after.items():
        for n in m["nodes"]:
            placed[n["capability"]].append(f"{key.replace('CM-', '')} {n['key']}")
    before = collections.defaultdict(list)
    for key, need in needs.items():
        for n in need["map"]["nodes"]:
            before[n["capability"]].append(f"{key.replace('CM-', '')} {n['key']}")

    # Dependencies.
    deps_out, deps_reject, deps_new = [], [], []
    existing = {(d["capability"], d["requires"], d["kind"]) for d in g["dependencies"]}
    after_set = set()
    for d in g["dependencies"]:
        a, b = d["capability"], d["requires"]
        if a not in retiring and b not in retiring:
            after_set.add((a, b, d["kind"]))
    def pair(x, y):
        return any((x, y, k) in after_set for k in ("requires", "benefits-from", "feedback"))

    def reaches(start, goal):
        """A path of hard dependencies from start to goal (the API refuses a cycle)."""
        seen, todo = set(), [start]
        while todo:
            x = todo.pop()
            if x == goal:
                return True
            if x not in seen:
                seen.add(x)
                todo += [b for a, b, k in after_set if a == x and k == "requires"]
        return False

    for d in g["dependencies"]:
        a, b = d["capability"], d["requires"]
        if a not in retiring and b not in retiring:
            continue
        na = target(a) if a in retiring else a
        nb = target(b) if b in retiring else b
        why = None
        if na is None or nb is None:
            gone = a if na is None else b
            why = f"{gone} became {D[gone]['where']}"
        elif na == nb:
            why = "would point at itself"
        elif pair(na, nb):
            why = "duplicates an existing edge"
        elif d["kind"] == "requires" and reaches(nb, na):
            why = f"would close a cycle of hard dependencies ({nb} already requires {na})"
        deps_reject.append({"id": d.get("id"), "edge": (a, b, d["kind"]), "why": why or f"moved to "
                            f"{na} -> {nb}"})
        if why is None:
            after_set.add((na, nb, d["kind"]))
            deps_out.append({**{k: d.get(k) for k in ("kind", "note", "state", "source", "locator",
                                                       "any_group", "condition", "phase")},
                             "capability": na, "requires": nb,
                             "note": ((d.get("note") or "") + f" (moved {dc.DAY} from {a} -> {b}, "
                                      "closeout phase 7)").strip()})
    for a, b, kind, cond in dc.NEW_DEPS:
        if a not in active or b not in active:
            problems.append(f"new dependency {a} -> {b}: inactive end")
        if pair(a, b):
            problems.append(f"new dependency {a} -> {b} exists")
        if kind == "requires" and reaches(b, a):
            problems.append(f"new dependency {a} -> {b} closes a cycle")
        after_set.add((a, b, kind))
        deps_new.append({"capability": a, "requires": b, "kind": kind, "condition": cond,
                         "note": f"closeout phase 7 ({dc.DAY})", "state": "INFERRED", "source": None,
                         "locator": "", "any_group": "", "phase": ""})

    # Library links.
    lib_moves = []
    lib_have = {(l["record"], l["capability"]) for l in library}
    for l in library:
        if l["capability"] in retiring:
            t = target(l["capability"])
            lib_moves.append({**l, "to": t, "action": "reject" if t is None or (l["record"], t) in lib_have
                              else "move"})
            if t:
                lib_have.add((l["record"], t))
    for rec, capc, action, note in dc.LIBRARY_FIX:
        lib_moves.append({"record": rec, "capability": capc, "action": action, "note": note,
                          "status": "", "id": next((l["id"] for l in library if l["record"] == rec
                                                    and l["capability"] == capc), None), "to": None})

    # Links: need categories from maps (policy section 4), domains as decided.
    need_cat = {n["map"]["key"]: next(c["name"] for c in g["categories"] if c["id"] == int(n["category_id"]))
                for n in needs.values()}
    want, want_need = {}, {}
    for key, m in maps_after.items():
        for n in m["nodes"]:
            k = (n["capability"], need_cat[key])
            rel = "supporting" if n.get("optional") else "required"
            want_need.setdefault(k, needs[key]["code"])
            if want.get(k) != "required":
                want[k] = rel
                want_need[k] = needs[key]["code"]
    cur = {(l["capability"], l["category"]): l for l in g["links"] if l["capability"] not in retiring}
    cur_all = collections.defaultdict(list)
    for l in g["links"]:
        if l["capability"] not in retiring:
            cur_all[(l["capability"], l["category"])].append(l)
    # Curated need links of active capabilities stay; a map can raise them to required.
    for k, l in cur.items():
        if k[1] not in domains and k[0] in active:
            if k not in want or l["relevance"] == "required":
                want[k] = l["relevance"]
    cur_dom = collections.defaultdict(set)
    for l in g["links"]:
        if l["category"] in domains:
            cur_dom[l["capability"]].add(l["category"])
    for code in active:
        doms = (dc.NEW[code]["domains"] if code in dc.NEW else
                D[code].get("domains", sorted(cur_dom.get(code, set()))))
        for dname in doms:
            if dname not in domains:
                problems.append(f"{code}: unknown domain {dname}")
            k = (code, dname)
            want[k] = cur[k]["relevance"] if k in cur else "supporting"
    link_add = sorted(k for k in want if k not in cur)
    link_drop = sorted(k for k in cur if k not in want)
    link_change = sorted(k for k in want if k in cur and cur[k]["relevance"] != want[k])
    link_drop_sourced = sorted(k for k in link_drop if cur[k].get("source"))
    # What apply.py posts: links are stored per need where a map places the
    # capability, per category for domains.
    link_ops = {
        "add": [[c, cat, want_need.get((c, cat)), want[(c, cat)]] for c, cat in link_add],
        "raise": [[c, cat, l["need"], want[(c, cat)]] for c, cat in link_change
                  for l in cur_all[(c, cat)] if l["relevance"] != want[(c, cat)]],
        "reject": [[c, cat, l["need"]] for c, cat in link_drop for l in cur_all[(c, cat)]],
    }
    for code in active:
        if not any(k[0] == code for k in want):
            problems.append(f"{code}: no need or domain link")

    return {
        "problems": problems, "retiring": sorted(retiring), "active": sorted(active),
        "target": {c: target(c) for c in retiring}, "moves": moves, "findings_cap": findings_cap,
        "findings_impl": findings_impl, "library": library, "lib_moves": lib_moves,
        "maps_after": maps_after, "need_fields": need_fields, "placed": placed, "before": before,
        "deps_out": deps_out, "deps_reject": deps_reject, "deps_new": deps_new,
        "link_add": link_add, "link_drop": link_drop, "link_change": link_change, "want": want,
        "link_drop_sourced": link_drop_sourced, "link_ops": link_ops,
        "sc_inherit": sc_inherit, "needs": needs,
    }


# ---------------------------------------------------------------- rendering
def esc(s):
    return str(s or "").replace("|", "\\|").replace("\n", " ")


def render(g, p):
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    D = dc.D
    out = []
    w = out.append
    disp = collections.Counter(D[c]["d"] for c in caps)
    w("# Capability disposition register")
    w("")
    w(f"Closeout phase 7 (`policies/capability-rationalisation.md`), {dc.DAY}. Graph revision "
      f"{g['graph_revision']}. Generated by `register.py` from `decisions.py` and the live export; "
      "`apply.py` applies the same data after the maintainer approves it as one batch.")
    w("")
    w(f"Capabilities now: {len(caps)}. After: {len(p['active'])} ({len(p['retiring'])} retired, "
      f"{len(dc.NEW)} new). Maps: 25, all kept. Needs and domains unchanged.")
    w("")
    w("| Disposition | Capabilities |")
    w("|---|---|")
    for k, label in dc.DISPOSITIONS.items():
        w(f"| {label} | {disp.get(k, 0)} |")
    w("")
    w("## Rules applied")
    w("")
    doc = textwrap.dedent(dc.__doc__.split("rules used throughout:")[1].strip("\n")).rstrip()
    w("```")
    w(doc)
    w("```")
    w("")
    w("## For the maintainer's decision")
    w("")
    for line in MAINTAINER_NOTES:
        w(f"- {line}")
    cand = sorted(c["code"] for c in caps.values() if c["status"] == "candidate" and c["code"] not in p["retiring"])
    gone = sorted(c["code"] for c in caps.values() if c["status"] == "candidate" and c["code"] in p["retiring"])
    w("- Existing candidates proposed for approval in this batch: " + ", ".join(f"`{c}`" for c in cand)
      + ". Candidates retired instead: " + ", ".join(f"`{c}`" for c in gone) + ".")
    if p["sc_inherit"]:
        w("- Safety-critical content moves into capabilities not yet marked safety-critical; they are "
          "marked safety-critical by the migration: " + "; ".join(
              f"`{t}` (from {', '.join(s)})" for t, s in sorted(p["sc_inherit"].items())) + ".")
    w("")
    w("## Gaps investigated (policy section 5)")
    w("")
    w("| Gap | Covered by | |")
    w("|---|---|---|")
    for gap, by, kind in dc.GAPS:
        w(f"| {gap} | {esc(by)} | {kind} |")
    w("")
    w("## Register")
    w("")
    w("Maps: node keys before the migration. Tech and designs: active technologies and designs or "
      "references on the capability now; they move as listed under Implementations. Findings: "
      "research findings on those implementations (findings attach to implementations, not "
      "capabilities, and move with them). Library: production library links. Deps: dependency "
      "edges touching the capability.")
    w("")
    w("| Code | Name now | Disposition | Result | Maps | Tech | Designs | Findings | Library | Deps | Reason |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    techs = collections.Counter()
    designs = collections.Counter()
    for i in g["implementations"]:
        if i["status"] != "rejected":
            (techs if i["kind"] == "technology" else designs)[i["capability"]] += 1
    lib = collections.Counter(l["capability"] for l in p["library"])
    deps = collections.Counter()
    for d in g["dependencies"]:
        deps[d["capability"]] += 1
        deps[d["requires"]] += 1
    for code in sorted(caps):
        d = D[code]
        c = caps[code]
        if d["d"] in (dc.MERGE, dc.TECH):
            result = f"into `{d['to'][0]}`" + (" (also " + ", ".join(f"`{x}`" for x in d.get("also", []))
                                                + ")" if d.get("also") else "")
            if d["d"] == dc.TECH:
                result = f"technology under `{d['to'][0]}`"
        elif d["d"] == dc.SPLIT:
            result = "into " + ", ".join(f"`{x}`" for x in d["to"] + d.get("also", []))
        elif d["d"] in (dc.REQ, dc.EXT):
            result = esc(d["where"])
        elif d["d"] == dc.RENAME:
            result = f"\"{esc(d['name'])}\""
        else:
            result = "kept"
        extras = []
        if d.get("description") and d["d"] != dc.RENAME:
            extras.append("description corrected")
        if d.get("domains") is not None:
            extras.append("domains: " + (", ".join(x.split(",")[0] for x in d["domains"]) or "none"))
        if extras:
            result += " (" + "; ".join(extras) + ")"
        status = "" if c["status"] == "approved" else f" ({c['status']})"
        sc = " SC" if c.get("safety_critical") else ""
        w(f"| `{code}` | {esc(c['name'])}{status}{sc} | {dc.DISPOSITIONS[d['d']].split(' as ')[0] if d['d'] not in (dc.TECH, dc.REQ, dc.EXT) else dc.DISPOSITIONS[d['d']].replace('Reclassify as ', '→ ')} "
          f"| {result} | {', '.join(p['before'].get(code, [])) or '-'} | {techs[code]} | {designs[code]} "
          f"| {p['findings_cap'][code]} | {lib[code]} | {deps[code]} | {esc(d.get('why', ''))} |")
    w("")
    w("## New capabilities")
    w("")
    w("| Code | Name | Domains | SC | From | Description | Failure modes |")
    w("|---|---|---|---|---|---|---|")
    for code, n in dc.NEW.items():
        w(f"| `{code}` | {esc(n['name'])} | {esc(', '.join(n['domains'])) or '-'} | "
          f"{'yes' if n['safety_critical'] else ''} | {esc(n['source'])} | {esc(n['description'])} | "
          f"{esc(' '.join(n['failure_modes']))} |")
    w("")
    w("## Capability maps after the migration (policy section 6)")
    w("")
    w("Each map's levels as rules: a bare code is required; `x if ...` is required where the condition "
      "holds; `any of` is satisfied by one; `for each` applies per member of the map's set. "
      "Thresholds shown are those that change.")
    for key in sorted(p["maps_after"]):
        m = p["maps_after"][key]
        need = p["needs"][key]
        ops = dc.MAPS.get(key, [])
        w("")
        w(f"### {key}: {need['name']}")
        w("")
        if not ops:
            w("Unchanged.")
            continue
        old = {n["key"]: n["capability"] for n in need["map"]["nodes"]}
        new = {n["key"]: n["capability"] for n in m["nodes"]}
        ch = []
        for k in sorted(set(old) | set(new)):
            if k not in new:
                ch.append(f"{k} `{old[k]}` removed")
            elif k not in old:
                ch.append(f"{k} `{new[k]}` added")
            elif old[k] != new[k]:
                ch.append(f"{k} `{old[k]}` → `{new[k]}`")
        if ch:
            w("Nodes: " + "; ".join(ch) + ".")
            w("")
        for level in ("minimum", "baseline", "improved"):
            t = p["need_fields"][key].get(f"{level}_threshold")
            if t:
                w(f"- {level.capitalize()} threshold, was: {esc(need.get(f'{level}_threshold'))}")
                w(f"  - now: {esc(t)}")
        for r in m["rules"]:
            w(f"- {r['level'].capitalize()} ({esc(r.get('label'))}): {mapops.fmt(r['expr']['all'])}")
        for op in ops:
            if op[0] in ("assume", "external", "boundary", "metric"):
                w(f"- {op[0].replace('assume', 'assumption').replace('boundary', 'safety boundary').replace('external', 'external dependency')} added: {esc(op[1])}")
            if op[0] == "accept":
                w(f"- {op[1]} acceptance added: {esc(op[2])}")
    w("")
    w("## Implementations")
    w("")
    w(f"{len(p['moves'])} technologies, designs and references change capability; nothing is deleted. "
      "Designs and references always sit with their technology (18 did not before: the 15 soilless "
      "designs under protected cultivation, the workbench and sawhorse packs, the pulp seedling pots).")
    w("")
    w("| Implementation | Kind | Status | From | To | Findings |")
    w("|---|---|---|---|---|---|")
    for mv in sorted(p["moves"], key=lambda x: (x["to"], x["kind"], x["code"])):
        w(f"| `{mv['code']}` | {mv['kind']} | {mv['status']} | `{mv['from']}` | `{mv['to']}` | "
          f"{p['findings_impl'].get(mv['code'], 0)} |")
    w("")
    for code, t in dc.NEW_TECH.items():
        w(f"New technology `{code}` ({esc(t['name'])}) under `{t['capability']}`: the retired "
          "capability's content as a method, same code.")
    w("")
    w("## Dependencies")
    w("")
    moved = [r for r in p["deps_reject"] if r["why"].startswith("moved")]
    rej = [r for r in p["deps_reject"] if not r["why"].startswith("moved")]
    w(f"{len(moved)} edges re-pointed to the canonical capability (old edge rejected, new one added with "
      f"a note), {len(rej)} rejected, {len(p['deps_new'])} added.")
    w("")
    w("| Edge | Outcome |")
    w("|---|---|")
    for r in p["deps_reject"]:
        a, b, k = r["edge"]
        w(f"| `{a}` {k} `{b}` | {esc(r['why'])} |")
    for d in p["deps_new"]:
        w(f"| `{d['capability']}` {d['kind']} `{d['requires']}` | added"
          + (f" (where {d['condition']})" if d["condition"] else "") + " |")
    w("")
    w("## Production library links")
    w("")
    w("Moved by confirming a new link and rejecting the old one with a note (as 2026-12-18), so the "
      "old mapping stays on record.")
    w("")
    w("| Record | Capability | Outcome |")
    w("|---|---|---|")
    for l in p["lib_moves"]:
        if l.get("note"):
            w(f"| {l['record']} | `{l['capability']}` | {l['action']}: {esc(l['note'])} |")
        elif l["action"] == "move":
            w(f"| {l['record']} | `{l['capability']}` | to `{l['to']}` |")
        else:
            w(f"| {l['record']} | `{l['capability']}` | rejected: "
              + ("already linked to the target" if l["to"] else
                 esc(f"content became {dc.D[l['capability']].get('where', '')}")) + " |")
    w("")
    w("## Need and domain links (policy section 4)")
    w("")
    w(f"A capability serves the need of each map that places it: required where its node is required, "
      f"supporting where optional. Existing need links stay. Domain links follow the technical "
      f"classification above. Needs reached through dependencies are shown by the site (section 8), "
      f"not stored. Retired capabilities keep their links as a record. Result: "
      f"{len(p['link_add'])} links added, {len(p['link_drop'])} rejected (kept on record), "
      f"{len(p['link_change'])} raised to required.")
    w("")
    w("| Capability | Added | Rejected |")
    w("|---|---|---|")
    by = collections.defaultdict(lambda: ([], []))
    for c, cat in p["link_add"]:
        by[c][0].append(cat)
    for c, cat in p["link_drop"]:
        by[c][1].append(cat + ("*" if (c, cat) in p["link_drop_sourced"] else ""))
    for c in sorted(by):
        w(f"| `{c}` | {esc(', '.join(by[c][0]))} | {esc(', '.join(by[c][1]))} |")
    w("")
    w("## Approval and acceptance")
    w("")
    for line in ACCEPTANCE:
        w(f"- {line}")
    w("")
    return "\n".join(out)


MAINTAINER_NOTES = [
    "Reversals of recent decisions: `soil-amendments` (named \"Amend soil composition\" 2026-12-15) "
    "merges into `soil-nutrient-acidity`; `shr-asset-inventory` (the 2026-12-15 merge target) keeps "
    "lending and gives its register to `mnt-asset-register`; the nodes placed 2026-12-15 for "
    "`food-farm-tools-self-build` (CM-FOOD FD20) and `mat-essential-chemicals` (CM-WATER WA14, "
    "CM-SANITATION S13) leave the maps.",
    "Safety-critical capabilities that change or are new cannot be approved without an independent "
    "check (API rule): the migration leaves them candidates and queues their graph reviews, unless you "
    "name another check.",
    "`air-respiratory-protection` holds three 3D-printed respirator designs; CM-CLOTHING's boundary "
    "says no DIY substitutes for certified PPE. Kept as research records; your call whether they stay "
    "linked as designs.",
    "The continuity minimum now cites the EU's 72-hour figure (Preparedness Union Strategy, March "
    "2025); national guidance may ask for longer.",
    "After the migration the capability architecture is locked (policy section 8): new capabilities "
    "only by your decision; research and engineering go to technologies and designs.",
]
ACCEPTANCE = [
    "Batch approval covers the structure: dispositions, names, descriptions, new capabilities, map "
    "nodes, rules and thresholds, moves and links. Non-safety-critical changed and new capabilities "
    "are approved by it; safety-critical ones wait for their graph review.",
    "Positive tests after apply: every retired code carries a Superseded note naming where its content "
    "went; every active capability has a need or domain link; every map rule names only nodes or sets, "
    "every node an active capability; no active implementation, dependency or library link names a "
    "retired capability; every design sits with its technology's capability; each new capability and "
    "renamed capability reads back as approved here; check_systems and QA pass with no new errors.",
    "Negative tests: a graph update placing a design under a retired capability is refused; a map rule "
    "naming a retired code fails the map check; approving a changed safety-critical capability without "
    "its review is refused (409); posting a capability whose code is retired is refused or flagged.",
    "Rollback: `apply.py --rollback` restores the pre-migration export (capabilities, maps, "
    "implementations, edges and library links) from its saved copy.",
]


def main(argv):
    g = json.load(open(argv[1]))
    counts = open(argv[2]).read()
    out = argv[3]
    os.makedirs(out, exist_ok=True)
    p = plan(g, counts)
    with open(os.path.join(out, "register.md"), "w") as f:
        f.write(render(g, p))
    keep = {k: v for k, v in p.items() if k not in ("needs",)}
    keep["findings_cap"] = dict(keep["findings_cap"])
    keep["placed"] = dict(keep["placed"])
    keep["before"] = dict(keep["before"])
    keep["want"] = [[k[0], k[1], v] for k, v in p["want"].items()]
    json.dump(keep, open(os.path.join(out, "plan.json"), "w"), indent=1, default=list)
    print(f"capabilities {len(g['capabilities'])} -> {len(p['active'])}; retiring {len(p['retiring'])}; "
          f"new {len(dc.NEW)}; moves {len(p['moves'])}; deps moved/rejected {len(p['deps_reject'])}, "
          f"new {len(p['deps_new'])}; library {len(p['lib_moves'])}; links +{len(p['link_add'])} "
          f"-{len(p['link_drop'])} ~{len(p['link_change'])}")
    if p["problems"]:
        print("PROBLEMS:", *p["problems"], sep="\n - ")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
