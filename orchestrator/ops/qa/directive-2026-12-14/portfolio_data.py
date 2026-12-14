"""Live data for the map portfolio (directive 2026-12-14, s5). Read-only."""
import json
import sys
import urllib.request
from collections import Counter, defaultdict

API = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8100"


def get(path):
    with urllib.request.urlopen(API + path, timeout=120) as r:
        return json.load(r)


cats = get("/categories")
g = get("/graph/export?candidates=true")
cat_by_id = {c["id"]: c for c in cats}
projects = get("/catalogue")["projects"]
caps = {c["code"]: c for c in g["capabilities"] + (g.get("pending") or [])}
impls = defaultdict(list)
for i in g["implementations"]:
    impls[i.get("capability")].append(i)

maps = [n for n in g["needs"] if (n.get("map") or {}).get("nodes")]
cap_maps = defaultdict(list)
for n in maps:
    for node in n["map"]["nodes"]:
        cap_maps[node["capability"]].append(n["map"]["key"])

print("== NEEDS")
for c in cats:
    if c["track"] != "need":
        continue
    prim = [n["map"]["key"] for n in maps if n["category_id"] == c["id"]]
    also = [n["map"]["key"] for n in maps if c["name"] in (n["map"].get("also_serves") or [])]
    links = [l for l in g["links"] if l.get("category") == c["name"]]
    lcaps = sorted({l["capability"] for l in links})
    projs = [p for p in projects if p.get("category") == c["name"] or c["name"] in (p.get("also_in") or [])]
    stages = Counter(p.get("stage") for p in projs)
    print(f"\n## {c['id']} L{c['layer']} {c['name']} focus={c['focus']} brief={'y' if c.get('brief') else 'n'}")
    print("   scope:", (c.get("scope") or "")[:300])
    print("   maps:", prim, "| also_serves from:", also)
    print("   linked caps:", len(lcaps), [f"{x} ({','.join(cap_maps.get(x, [])) or '-'})" for x in lcaps if not cap_maps.get(x) or not set(cap_maps[x]) & set(prim)][:20])
    print("   projects:", len(projs), dict(stages))
    other_needs = [n["code"] for n in g["needs"] if n["category_id"] == c["id"] and not (n.get("map") or {}).get("nodes")]
    if other_needs:
        print("   need records without map:", other_needs)

print("\n== MAPS")
for n in sorted(maps, key=lambda n: n["map"]["key"]):
    m = n["map"]
    print(f"\n## {m['key']} [{n['status']}] {n['name']} -> {cat_by_id[n['category_id']]['name']}")
    print("   desired:", (n.get("desired_state") or "")[:260])
    print("   primary:", m.get("primary"), "| also_serves:", m.get("also_serves"))
    print("   boundary:", (m.get("boundary") or "")[:200])
    for node in m["nodes"]:
        c = caps.get(node["capability"], {})
        shared = [k for k in cap_maps[node["capability"]] if k != m["key"]]
        print(f"     {node['key']} {node['capability']}{' (opt)' if node.get('optional') else ''}: {c.get('name')} "
              f"[{c.get('status')}] impl={len(impls.get(node['capability'], []))}" + (f" ALSO {shared}" if shared else ""))
    print("   acceptance:", n.get("acceptance"))

print("\n== CAPABILITIES ON NO MAP")
for code, c in sorted(caps.items()):
    if code not in cap_maps:
        cl = sorted({l.get("category") for l in g["links"] if l["capability"] == code})
        print(f"   {code}: {c.get('name')} [{c.get('status')}] impl={len(impls.get(code, []))} cats={cl}")
print("\n== CAPABILITIES ON SEVERAL MAPS")
for code, ks in sorted(cap_maps.items()):
    if len(ks) > 1:
        print(f"   {code}: {caps.get(code, {}).get('name')} {ks}")
