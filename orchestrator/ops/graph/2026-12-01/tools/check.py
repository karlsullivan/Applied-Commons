"""Check each update against Applied Commons' own graph models (GraphUpdate)
and the reference rules apply_update() enforces that can be checked offline:
codes resolve, sources referenced exist, categories are in the taxonomy.
Usage: python check.py <orchestrator dir> <update.json>..."""
import json, sys, re, pathlib
orch = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(orch / "app"))
import graph  # noqa: E402

tax = (orch / "orchestrator/policies/taxonomy.md").read_text()
CATS = {m.strip().lower() for m in re.findall(r"\|\s*(?:\*\*)?[0-9—\- A-Za-z]*?(?:\*\*)?\s*\|\s*([A-Z][A-Za-z ,]+?)\s*\|", tax)}
CATS |= {m.strip().lower() for m in re.findall(r"^\|\s*([A-Z][A-Za-z ,]+?)\s*\|", tax, re.M)}

bad = 0
allcaps = set()
docs = [json.load(open(p)) for p in sys.argv[2:]]
allkeys = set()
for d in docs:
    allcaps |= {c["code"] for c in d["update"]["capabilities"]}
    allkeys |= {s["key"] for s in d["update"]["sources"]}
for p, d in zip(sys.argv[2:], docs):
    u = d["update"]
    clean = json.loads(json.dumps(u))
    for i in clean["implementations"]:
        i.pop("project", None)
    for x in clean["implementations"] + clean["dependencies"]:
        for k in ("capability", "requires"):
            if str(x.get(k, "")).startswith("@cap:"):
                x[k] = "resolved-at-import"
    m = graph.GraphUpdate(**clean)
    keys = allkeys  # sources from earlier updates are in graph_sources once imported
    def src(k, where):
        global bad
        if k and k not in keys:
            print(f"  {p}: unknown source {k} in {where}"); bad += 1
    for l in u["links"]:
        src(l.get("source"), f"link {l['capability']}")
        if l.get("category") and l["category"].lower() not in CATS:
            print(f"  {p}: category not in taxonomy: {l['category']}"); bad += 1
    for n in u["needs"]:
        if n["category"].lower() not in CATS:
            print(f"  {p}: need category not in taxonomy: {n['category']}"); bad += 1
    for dep in u["dependencies"]:
        src(dep.get("source"), f"dependency {dep['capability']}")
        for k in ("capability", "requires"):
            if not dep[k].startswith("@cap:") and dep[k] not in allcaps:
                print(f"  {p}: dependency references unknown capability {dep[k]}"); bad += 1
    for i in u["implementations"]:
        if not i["capability"].startswith("@cap:") and i["capability"] not in allcaps:
            print(f"  {p}: implementation {i['code']} on unknown capability {i['capability']}"); bad += 1
        for q, a in i.get("validation", {}).items():
            src(a.get("source"), f"{i['code']}.{q}")
            if q not in graph.VALIDATION:
                print(f"  {p}: {i['code']} unknown validation key {q}"); bad += 1
        for k in i.get("comparison", {}):
            if k not in graph.COMPARISON:
                print(f"  {p}: {i['code']} comparison key {k} is not in COMPARISON (would be dropped)"); bad += 1
        if graph.parse_range(i.get("evidence_maturity"), "E", 5) is None or graph.parse_range(i.get("bootstrap_level"), "B", 7) is None:
            print(f"  {p}: {i['code']} unreadable B/E level"); bad += 1
        if i.get("licence_class") not in graph.LICENCE_CLASSES:
            print(f"  {p}: {i['code']} licence_class {i.get('licence_class')}"); bad += 1
    print(f"ok {p}: {len(m.needs)} needs, {len(m.capabilities)} capabilities, {len(m.links)} links, "
          f"{len(m.dependencies)} deps, {len(m.implementations)} implementations, {len(m.sources)} sources")
print("problems:", bad)
sys.exit(1 if bad else 0)
