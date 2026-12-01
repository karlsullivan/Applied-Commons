"""Summarise production-library items: per proposed capability, categories and item names."""
import re, html, glob, sys, json, collections
def text(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
items = []
for p in glob.glob(sys.argv[1] + "/production-item-*.html"):
    raw = open(p, encoding="utf-8").read()
    name = text(re.search(r'<h1 class="title">(.*?)</h1>', raw, re.S).group(1))
    box = {text(k): text(v) for k, v in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>', raw, re.S)}
    caps = re.findall(r'CAP\d\d', text(raw[raw.find('Proposed capabilities'):raw.find('Proposed capabilities') + 600])) if 'Proposed capabilities' in raw else []
    items.append({"name": name, "id": box.get("ID", ""), "category": box.get("Category", ""), "kind": box.get("Kind", ""),
                  "systems": box.get("Systems", ""), "bootstrap": box.get("Bootstrap level", ""), "evidence": box.get("Evidence", ""), "caps": sorted(set(caps))})
json.dump(items, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
c = collections.Counter(cap for i in items for cap in i["caps"])
print(len(items), "items"); print(c.most_common())
print(collections.Counter(i["evidence"] for i in items).most_common(5))
print(collections.Counter(i["bootstrap"] for i in items).most_common(5))
