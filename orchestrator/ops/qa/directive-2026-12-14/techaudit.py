"""Technology and design relationships (read-only): organisations or collections
recorded as designs, software or models recorded as implementations,
designs without their technology, technologies on another capability."""
import json, re, sys
from collections import defaultdict
g = json.load(open(sys.argv[1]))
caps = {c["code"]: c for c in g["capabilities"]}
imps = [i for i in g["implementations"] if i["status"] != "rejected"]
by = {i["code"]: i for i in imps}
techs = defaultdict(list)
for i in imps:
    if i["project_id"] is None and i["technology"] is None:
        techs[i["capability"]].append(i["code"])
realised = defaultdict(list)
for i in imps:
    if i["technology"]:
        realised[i["technology"]].append(i["code"])
ORG = re.compile(r"\b(cooperative|co-operative|association|network|foundation|organisation|organization|charity|NGO|movement|consortium|company|community of)\b", re.I)
COLL = re.compile(r"\b(factsheets|library of|catalogue|database|collection of|wiki|directory|courses|training)\b", re.I)
SOFT = re.compile(r"\b(python|package|software|modelling|modeling|simulation|model library|R/Shiny|firmware|app\b|web app|server|platform|library implementing)\b", re.I)
out = defaultdict(list)
for i in imps:
    d = f"{i['name']} {i['description'] or ''}"
    cap = caps.get(i["capability"])
    if cap is None:
        out["on a missing or retired capability"].append(i["code"]); continue
    if ORG.search(d) or COLL.search(d):
        out["organisation, collection or training as a design"].append(f"{i['code']} ({i['capability']}, {i['status']})")
    if SOFT.search(d) and i["role"] == "candidate_implementation" and not cap["code"].startswith(("comms-", "info-", "skl-", "mnt-", "exc-", "gov-", "liv-", "shr-")):
        out["software or model as an implementation of a physical function"].append(f"{i['code']} ({i['capability']}, role {i['role']})")
    if i["project_id"] is not None and i["technology"] is None and techs.get(i["capability"]):
        out["design without its technology (capability has technologies)"].append(f"{i['code']} ({i['capability']}; technologies {techs[i['capability']]})")
    if i["technology"] and by.get(i["technology"]) and by[i["technology"]]["capability"] != i["capability"]:
        out["technology on another capability"].append(f"{i['code']} -> {i['technology']} ({i['capability']} vs {by[i['technology']]['capability']})")
for k, v in out.items():
    print(f"== {k}: {len(v)}")
    for x in v:
        print("  ", x)
print("implementations", len(imps), "| technologies (no project, no technology)", sum(len(v) for v in techs.values()),
      "| designs realising a technology", sum(len(v) for v in realised.values()),
      "| designs with a project and no technology", sum(1 for i in imps if i["project_id"] is not None and i["technology"] is None))
