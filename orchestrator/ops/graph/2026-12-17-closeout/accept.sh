#!/usr/bin/env bash
# Final redevelopment closeout acceptance (policies/final-redevelopment-closeout.md,
# item 6). Runs the phase 8 acceptance first, then the closeout items. Changes
# nothing. Output is split into software, data migration and outstanding research.
#   sudo bash accept.sh            (live: the phase 8 checks also run as hermes)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${REPO:-$(cd "$HERE/../../../.." && pwd)}
API=${API:-http://127.0.0.1:8100}
PG=${PG:-ac-postgres}
FAIL=0
ok() { echo "ok    $*"; }
bad() { echo "FAIL  $*"; FAIL=1; }
is() { if [ "$2" = "$3" ]; then ok "$1: $2"; else bad "$1: $2, expected $3"; fi; }
U=$(docker exec "$PG" printenv POSTGRES_USER); DB=$(docker exec "$PG" printenv POSTGRES_DB)
q() { docker exec -i "$PG" psql -q -At -U "$U" -d "$DB" -c "$1"; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT

echo "######## SOFTWARE"
echo "== Phase 8 acceptance (record kinds, relations, refusals, authority boundary)"
if REPO="$REPO" API="$API" PG="$PG" bash "$REPO/orchestrator/ops/graph/2026-12-17-phase8/accept.sh" > "$T/p8.txt" 2>&1; then
  sed 's/^/  /' "$T/p8.txt"; ok "phase 8 acceptance: $(tail -1 "$T/p8.txt")"
else
  sed 's/^/  /' "$T/p8.txt"; bad "phase 8 acceptance: $(tail -1 "$T/p8.txt")"
fi

echo "== Knowledge inherited along the graph (item 1)"
CODES="ws-lathe-manual mach-gingery-bootstrap mech-motor-pm centrifugal-pump-magnetic food-aquaponics food-aquaponics-media-bed food-fish-ras"
for c in $CODES; do
  curl -fsS "$API/graph/implementations/$c/knowledge" -o "$T/k-$c.json" || bad "$c: no knowledge returned"
done
S=$(curl -fsS -w "%{time_total}" "$API/graph/knowledge" -o "$T/all.json") && ok "bulk retrieval: $(stat -c %s "$T/all.json") bytes in $S s" || bad "bulk retrieval failed"
python3 -I - "$T" <<'PY' || FAIL=1
import json, os, re, sys
t = sys.argv[1]
fail = 0
def k(code):
    return json.load(open(os.path.join(t, f"k-{code}.json")))
# subject, inherited-from, every step the path must take, what it must carry
CASES = [
    ("ws-lathe-manual", "ws-lathe", ["specialises"], "failure_modes"),
    ("mach-gingery-bootstrap", "ws-lathe", ["realises", "specialises"], "failure_modes"),
    ("mech-motor-pm", "mech-electric-motors", ["specialises"], "failure_modes"),
    ("centrifugal-pump-magnetic", "mech-electric-motors", ["specialises", "enabled-by"], "failure_modes"),
    ("food-aquaponics", "mech-electric-motors", ["composed-of", "enabled-by"], "assessments"),
    ("food-aquaponics", "food-fish-ras", ["composed-of"], "assessments"),
    ("food-aquaponics", "aqua-fao-tp589", ["described-by"], "findings"),
    ("food-aquaponics-media-bed", "food-aquaponics", ["specialises"], "failure_modes"),
    ("food-aquaponics-media-bed", "food-fish-ras", ["specialises", "composed-of"], "assessments"),
]
for subject, frm, vias, what in CASES:
    rows = [r for r in k(subject)["inherited"] if r["from"]["code"] == frm
            and [p["via"] for p in r["path"]] == vias]
    n = sum(len(r[what]) for r in rows)
    line = f"{subject} inherits {what} from {frm} via {' then '.join(vias)}: {n}"
    print(("ok    " if n else "FAIL  ") + line + (f"  [{rows[0]['path_text']}]" if rows else ""))
    fail |= not n
# What never passes between records (closeout item 1).
STANDING = re.compile(r"approv|certif|validat|grade|licen", re.I)
NUMBER = re.compile(r"\d")
leaks = []
for code in set(c[0] for c in CASES) | {"food-fish-ras"}:
    for r in k(code)["inherited"]:
        extra = set(r) - {"from", "path", "path_text", "applies", "findings", "assessments",
                          "failure_modes", "conclusions"}
        if extra:
            leaks.append(f"{code} <- {r['from']['code']}: carries {sorted(extra)}")
        for a in r["assessments"]:
            if STANDING.search(a.get("attribute", "")):
                leaks.append(f"{code} <- {r['from']['code']}: standing {a['attribute']}")
            if NUMBER.search(json.dumps(a.get("value"))) and not (a.get("source") and a.get("state") == "SUPPORTED"):
                leaks.append(f"{code} <- {r['from']['code']}: unsourced figure {a['attribute']}")
print(("ok    " if not leaks else "FAIL  ") + "never inherited (approval, certification, validation, "
      "unsourced figures): " + ("none passed" if not leaks else "; ".join(leaks[:5])))
fail |= bool(leaks)
w = k("food-aquaponics")["withheld"]
print(f"      withheld on food-aquaponics, counted not hidden: {w}")
print(f"      rule: {k('food-aquaponics')['rule'][:300]}")
sys.exit(fail)
PY

echo "== Research by technical subject (item 2)"
is "queued or running jobs on unresolved questions" \
   "$(q "SELECT count(*) FROM jobs j JOIN questions q ON q.id = j.question_id WHERE j.status IN ('queued', 'running') AND q.subject_unresolved")" 0
is "findings not linked to the job that produced them" "$(q "SELECT count(*) FROM findings WHERE job_id IS NULL")" 0

echo "== Engineering checks (item 5)"
cd "$REPO"
for t in calc/tests/test_worked_examples.py calc/tests/test_methods.py calc/tests/test_pack_regression.py \
         packs/tests/test_check_packs.py systems/tests/test_check_systems.py; do
  if PYTHONDONTWRITEBYTECODE=1 python3 -I "$t" > "$T/t.txt" 2>&1; then
    ok "$t: $(grep -c '^ok' "$T/t.txt") passed"
  else
    bad "$t"; tail -5 "$T/t.txt"
  fi
done
for p in WB PB; do
  if PYTHONDONTWRITEBYTECODE=1 python3 -I "packs/AC-BP-$p/B/tools/check.py" > "$T/c.txt" 2>&1; then
    ok "AC-BP-$p B tools/check.py: $(tail -1 "$T/c.txt")"
  else
    bad "AC-BP-$p B tools/check.py"; grep FAIL "$T/c.txt"
  fi
done
PYTHONDONTWRITEBYTECODE=1 python3 -I systems/check_systems.py --api "$API" > "$T/s.txt" 2>&1 \
  && ok "systems against the live graph: $(tail -1 "$T/s.txt")" || { bad "systems"; cat "$T/s.txt"; }
cd /

echo
echo "######## DATA MIGRATION"
echo "== Catalogue corrections (item 3)"
kids() { q "SELECT string_agg(c.code, ' ' ORDER BY c.code) FROM implementations c JOIN implementations p ON p.id = c.parent_id WHERE p.code = '$1' AND c.status <> 'rejected'"; }
is "lathes" "$(kids ws-lathe)" "ws-lathe-cnc ws-lathe-manual"
is "mills" "$(kids ws-milling)" "ws-milling-cnc"
is "electric motors" "$(kids mech-electric-motors)" "mech-motor-induction mech-motor-pm"
is "aquaponics" "$(kids food-aquaponics)" "food-aquaponics-dwc food-aquaponics-media-bed food-aquaponics-nft"
is "superseded machining records kept and rejected" \
   "$(q "SELECT string_agg(code || ' ' || status, ', ' ORDER BY code) FROM implementations WHERE code IN ('ws-manual-machining', 'ws-cnc-machining')")" \
   "ws-cnc-machining rejected, ws-manual-machining rejected"
is "designs left on a rejected technology" \
   "$(q "SELECT count(*) FROM implementations d JOIN implementations t ON t.id = d.technology_id WHERE t.status = 'rejected' AND d.status <> 'rejected'")" 0
is "references" "$(q "SELECT count(*) FROM implementations WHERE kind = 'reference' AND status <> 'rejected'")" 6
echo "food map nodes added: $(q "SELECT string_agg(x->>'key' || ' ' || (x->>'capability'), ', ') FROM needs, jsonb_array_elements(map->'nodes') x WHERE code = 'food-production-year-round' AND x->>'key' IN ('FD21', 'FD22')")"

echo "== Production library reconciliation (item 4)"
q "SELECT 'links ' || status || ' ' || target_type || ': ' || count(*) FROM library_links GROUP BY status, target_type ORDER BY status, target_type"
q "WITH r AS (SELECT lr.id, bool_or(l.status = 'confirmed') c, bool_or(l.status = 'candidate') k, bool_or(l.status = 'rejected') x
              FROM library_records lr LEFT JOIN library_links l ON l.record_id = lr.id GROUP BY lr.id)
   SELECT 'records ' || count(*) || ': confirmed ' || count(*) FILTER (WHERE c) || ', candidate only ' || count(*) FILTER (WHERE k AND NOT c)
          || ', rejected only ' || count(*) FILTER (WHERE x AND NOT c AND NOT k) || ', unresolved ' || count(*) FILTER (WHERE NOT coalesce(c OR k OR x, false)) FROM r"
echo "unresolved technical records: $(q "SELECT string_agg(entity_type || ' ' || n, ', ' ORDER BY n DESC) FROM (SELECT lr.entity_type, count(*) n FROM library_records lr WHERE lr.entity_type IN ('items', 'material_product_nodes', 'resources', 'process_routes', 'designs', 'shared_modules') AND NOT EXISTS (SELECT 1 FROM library_links l WHERE l.record_id = lr.id) GROUP BY 1) x")"
is "confirmed links to a rejected technology" \
   "$(q "SELECT count(*) FROM library_links l JOIN implementations i ON i.id = l.target_id WHERE l.target_type = 'implementation' AND l.status = 'confirmed' AND i.status = 'rejected'")" 0

echo "== Pack revisions"
q "SELECT d.code || ' ' || r.pack_id || ' ' || r.revision || ' ' || r.status FROM design_revisions r JOIN implementations d ON d.id = r.design_id WHERE r.status <> 'superseded' ORDER BY r.pack_id"
is "released revisions" "$(q "SELECT string_agg(pack_id || ' ' || revision, ', ' ORDER BY pack_id) FROM design_revisions WHERE status = 'released'")" "AC-BP-PB B, AC-BP-WB B"

echo
echo "######## OUTSTANDING RESEARCH"
for t in questions findings; do
  echo "$t: $(q "SELECT count(*) FILTER (WHERE subject_implementation_id IS NOT NULL) || ' on a technology, design or reference, ' || count(*) FILTER (WHERE subject_capability_id IS NOT NULL) || ' on a capability, ' || count(*) FILTER (WHERE subject_unresolved) || ' with no resolved subject (history), of ' || count(*) FROM $t")"
done
echo "technologies by status: $(q "SELECT string_agg(status || ' ' || n, ', ') FROM (SELECT status, count(*) n FROM implementations WHERE kind = 'technology' GROUP BY 1 ORDER BY 1) x")"
echo "capabilities by status: $(q "SELECT string_agg(status || ' ' || n, ', ') FROM (SELECT status, count(*) n FROM capabilities GROUP BY 1 ORDER BY 1) x")"
echo "jobs queued or running: $(q "SELECT coalesce(string_agg(job_type || ' ' || status || ' ' || n, ', '), 'none') FROM (SELECT job_type, status, count(*) n FROM jobs WHERE status IN ('queued', 'running') GROUP BY 1, 2 ORDER BY 1, 2) x")"
echo "safety-critical records still candidates: $(q "SELECT string_agg(kind || ' ' || n, ', ') FROM (SELECT kind, count(*) n FROM implementations WHERE safety_critical AND status = 'candidate' GROUP BY 1 ORDER BY 1) x")"

echo
[ "$FAIL" = 0 ] && echo "CLOSEOUT ACCEPTANCE PASS" || echo "CLOSEOUT ACCEPTANCE FAIL"
exit "$FAIL"
