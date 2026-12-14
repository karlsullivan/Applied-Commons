#!/usr/bin/env bash
# Directive 2026-12-14, section 9: acceptance checks on the deployed system
# (as karl). Read-only: SQL against production, the live API, and a site
# build from the deployed Apollo code into a temporary directory.
set -uo pipefail
API=http://127.0.0.1:8100
CP=/srv/orchestrator/control-plane
U=$(docker exec ac-postgres printenv POSTGRES_USER); DB=$(docker exec ac-postgres printenv POSTGRES_DB)
q() { docker exec -i ac-postgres psql -q -At -F' | ' -U "$U" -d "$DB" -c "$1"; }
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
DEPLOYED='2026-12-14 12:22'

echo "== 1-2 needs and technical domains"
q "SELECT track, count(*) FROM need_categories GROUP BY track ORDER BY 1"
curl -fsS "$API/categories" -o "$W/cats.json"
python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); from collections import Counter; print("API:", dict(Counter(x["track"] for x in c)), "| domains:", [x["name"] for x in c if x["track"]=="domain"])' "$W/cats.json"

echo "== 3 technical domains cannot drive research"
python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); print("domains with discovery focus:", [x["name"] for x in c if x["track"]!="need" and x["focus"]])' "$W/cats.json"
echo "jobs for a non-need category created since the deploy: $(q "SELECT count(*) FROM jobs j JOIN need_categories c ON j.input->>'category_id' = c.id::text WHERE c.track <> 'need' AND j.created_at > '$DEPLOYED'")"
echo "queued or running jobs for a non-need category: $(q "SELECT count(*) FROM jobs j JOIN need_categories c ON j.input->>'category_id' = c.id::text WHERE c.track <> 'need' AND j.status IN ('queued', 'running')")"
echo "jobs created since the deploy, by type: $(q "SELECT coalesce(string_agg(job_type || ' ' || n, ', '), 'none') FROM (SELECT job_type, count(*) n FROM jobs WHERE created_at > '$DEPLOYED' GROUP BY 1) x")"

echo "== 4 maps reference canonical capabilities"
q "WITH nodes AS (SELECT n.map->>'key' AS map, x->>'capability' AS cap FROM needs n, jsonb_array_elements(n.map->'nodes') x WHERE n.map ? 'nodes')
   SELECT 'map nodes ' || count(*)
      || ' | on no capability ' || count(*) FILTER (WHERE c.id IS NULL)
      || ' | on a rejected or retired capability ' || count(*) FILTER (WHERE c.status = 'rejected')
      || ' | naming an implementation ' || count(*) FILTER (WHERE EXISTS (SELECT 1 FROM implementations i WHERE i.code = nodes.cap))
      || ' | capabilities used by 2+ maps ' || (SELECT count(*) FROM (SELECT cap FROM nodes GROUP BY cap HAVING count(DISTINCT map) > 1) s)
   FROM nodes LEFT JOIN capabilities c ON c.code = nodes.cap"

echo "== 5 technologies and projects classified"
q "SELECT 'implementations ' || count(*) || ' | technologies (no project, no technology) ' || count(*) FILTER (WHERE project_id IS NULL AND module_id IS NULL AND technology_id IS NULL)
   || ' | designs with a project ' || count(*) FILTER (WHERE project_id IS NOT NULL)
   || ' | on a rejected capability ' || count(*) FILTER (WHERE capability_id IN (SELECT id FROM capabilities WHERE status = 'rejected') AND status <> 'rejected')
   FROM implementations WHERE status <> 'rejected'"
q "SELECT 'agent updates since pieces 7+8: ' || count(*) || ', with refusals: ' || count(*) FILTER (WHERE COALESCE((counts->>'skipped')::int, 0) > 0) FROM graph_updates WHERE created_at > '2026-12-14 11:29'"

echo "== 6 duplicates prevented"
q "SELECT 'source addresses shared by two live projects: ' || count(*) FROM (SELECT lower(rtrim(u, '/')) u FROM projects p, jsonb_array_elements_text(p.source_uris) u WHERE p.status <> 'merged' GROUP BY 1 HAVING count(DISTINCT p.id) > 1) s"
q "SELECT 'merged projects: ' || count(*) FROM projects WHERE status = 'merged'"
q "SELECT 'capabilities with the same name: ' || count(*) FROM (SELECT lower(name) FROM capabilities WHERE status <> 'rejected' GROUP BY 1 HAVING count(*) > 1) s"

echo "== 7 preliminary records get no page (site built from the deployed code)"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$CP/src" APOLLO_AC_API_URL="$API" "$CP/.venv/bin/python" -m orchestrator.ac_site --out "$W/site" > "$W/build.txt" 2>&1 || tail -5 "$W/build.txt"
"$CP/.venv/bin/python" - "$W/site" "$API" <<'PY'
import json, os, sys, urllib.request
sys.path.insert(0, "/srv/orchestrator/control-plane/src")
root, api = sys.argv[1:3]
files = set(os.listdir(root))
projects = json.load(urllib.request.urlopen(api + "/catalogue", timeout=120))["projects"]
pages = {f for f in files if f.startswith("project-") and f.endswith(".html") and not f.endswith("-research.html")}
prelim = [p for p in projects if p.get("stage") in ("discovered", "screened", "parked")]
from orchestrator.ac_site import Site
paged = [p for p in prelim if Site.project_file(p) in pages]
print(f"html pages {sum(f.endswith('.html') for f in files)} | projects {len(projects)} | project pages {len(pages)} | "
      f"preliminary projects {len(prelim)}, with a page {len(paged)}")
for p in paged[:5]:
    print("   a preliminary project with a page (research, design or findings):", p.get("code"))
PY

BEFORE=${1:-/home/karl/actax2/prod.sql}  # a plain pg_dump taken before the migration
echo "== 8 knowledge, evidence and traceability kept ($BEFORE -> now)"
for t in findings questions graph_sources capability_links implementations capabilities projects project_categories library_findings library_links need_briefs; do
  before=$(awk -v t="COPY public.$t " 'index($0, t) == 1 {on=1; next} on && $0 == "\\." {on=0} on {n++} END {print n+0}' "$BEFORE")
  echo "$t: $before -> $(q "SELECT count(*) FROM $t")"
done
q "SELECT 'retired categories ' || count(*) || ', with a successor ' || count(successor_id) FROM need_categories WHERE track = 'retired'"
curl -fsS "$API/graph/export?candidates=true" -o "$W/g.json"
python3 -c 'import json,sys; g=json.load(open(sys.argv[1])); r=g.get("retired") or []; print("retired capabilities", len(r), "| with a decision note", sum(1 for x in r if x.get("decision_note")))' "$W/g.json"
ls "$W"/site/tech-*.html >/dev/null && python3 - "$W/g.json" "$W/site" <<'PY'
import json, os, sys
g = json.load(open(sys.argv[1])); root = sys.argv[2]
r = g.get("retired") or []
missing = [x["code"] for x in r if not os.path.exists(os.path.join(root, f"tech-{x['code']}.html"))]
print("retired capabilities keeping their address:", len(r) - len(missing), "of", len(r), missing[:5])
PY

echo "== 9 acceptance logic and safety gates"
q "SELECT 'maps ' || count(*) || ', approved ' || count(*) FILTER (WHERE status = 'approved') FROM needs WHERE map ? 'nodes'"
q "SELECT 'safety-critical capabilities ' || count(*) FILTER (WHERE safety_critical) || ', implementations ' || (SELECT count(*) FILTER (WHERE safety_critical) FROM implementations) FROM capabilities"
mkdir -p "$W/qa"
python3 /srv/orchestrator/tenants/applied-commons/workspaces/Applied-Commons/orchestrator/ops/qa/run_qa.py --api "$API" --site "file://$W/site" --out "$W/qa" >/dev/null; echo "run_qa exit $?"
grep "findings" "$W/qa/summary.txt" | head -1

echo "== 10 agents complete work without new content"
q "SELECT job_type || ': completed ' || count(*) || ', with no findings ' || count(*) FILTER (WHERE jsonb_typeof(output->'findings') = 'array' AND jsonb_array_length(output->'findings') = 0) FROM jobs WHERE status = 'completed' AND completed_at > '2026-12-14 11:29' AND job_type IN ('literature-collection', 'library-research', 'candidate-assessment', 'project-relations') GROUP BY job_type ORDER BY 1"
q "SELECT 'library research results with no findings: ' || count(*) FROM library_research r WHERE r.created_at > '2026-12-14 11:29' AND NOT EXISTS (SELECT 1 FROM library_findings f WHERE f.research_id = r.id)" 2>&1 | head -2
echo "DONE"
