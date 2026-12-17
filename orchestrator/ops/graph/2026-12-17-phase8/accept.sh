#!/usr/bin/env bash
# Phase 8 acceptance (policies/database-architecture-correction.md), after
# migration 035 and p8_graph.py --apply. Changes nothing: the refused writes
# run in a transaction that is rolled back.
#   sudo bash accept.sh                     (live: also checks as hermes)
#   PG=acp8-pg API=http://127.0.0.1:8198 TOKEN=FILE bash accept.sh   (copy)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PG=${PG:-ac-postgres}
API=${API:-http://127.0.0.1:8100}
TOKEN=${TOKEN:-/etc/ac-maintainer/token}
REPO=${REPO:-$(cd "$HERE/../../../.." && pwd)}
ENVF=/srv/orchestrator/tenants/applied-commons/data/ac.env
FAIL=0
ok() { echo "ok    $*"; }
bad() { echo "FAIL  $*"; FAIL=1; }
is() { if [ "$2" = "$3" ]; then ok "$1: $2"; else bad "$1: $2, expected $3"; fi; }
U=$(docker exec "$PG" printenv POSTGRES_USER); DB=$(docker exec "$PG" printenv POSTGRES_DB)
q() { docker exec -i "$PG" psql -q -At -U "$U" -d "$DB" -c "$1"; }

echo "== Record kinds (section 1)"
q "SELECT kind || ' ' || status || ' ' || count(*) FROM implementations GROUP BY kind, status ORDER BY 1"
is "designs or references without a technology, or technologies with one" \
   "$(q "SELECT count(*) FROM implementations WHERE (kind = 'technology') <> (technology_id IS NULL)")" 0
is "designs or references naming something other than a technology" \
   "$(q "SELECT count(*) FROM implementations d JOIN implementations t ON t.id = d.technology_id WHERE t.kind <> 'technology'")" 0

echo "== Specialisation and relations (section 2)"
q "SELECT c.code || ' specialises ' || p.code FROM implementations c JOIN implementations p ON p.id = c.parent_id ORDER BY 1"
q "SELECT a.code || ' ' || r.kind || ' ' || b.code || ' (' || r.state || coalesce(', ' || s.key, '') || ')'
   FROM technology_relations r JOIN implementations a ON a.id = r.technology_id
   JOIN implementations b ON b.id = r.related_id LEFT JOIN graph_sources s ON s.id = r.source_id
   WHERE r.status = 'active' ORDER BY 1"
is "centrifugal pump specialisations" \
   "$(q "SELECT string_agg(c.code, ' ' ORDER BY c.code) FROM implementations c JOIN implementations p ON p.id = c.parent_id WHERE p.code = 'centrifugal-pump'")" \
   "centrifugal-pump-magnetic centrifugal-pump-sealed"

echo "== The rope pump (section 3)"
is "rope-pump | its design" \
   "$(q "SELECT t.kind || ' ' || t.status || ' project ' || coalesce(t.project_id::text, 'none') || ' | ' || d.kind || ' ' || d.status || ' project ' || p.code || ' realises rope-pump ' || (d.technology_id = t.id) FROM implementations t, implementations d JOIN projects p ON p.id = d.project_id WHERE t.code = 'rope-pump' AND d.code = 'rope-pump-practica-irc'")" \
   "technology approved project none | design candidate project c147-rope-pump-practica-foundation-irc-design realises rope-pump true"
echo "evidence kept on rope-pump: $(q "SELECT coalesce(string_agg(attribute || ' ' || state, ', ' ORDER BY id), 'none') FROM graph_assessments WHERE subject_type = 'implementation' AND subject_id = (SELECT id FROM implementations WHERE code = 'rope-pump')")"
is "live technologies sharing a name" \
   "$(q "SELECT count(*) FROM (SELECT lower(name) FROM implementations WHERE kind = 'technology' AND status <> 'rejected' GROUP BY 1 HAVING count(*) > 1) x")" 0

echo "== Research subjects (section 4)"
for t in questions findings; do
  echo "$t: $(q "SELECT count(*) FILTER (WHERE subject_implementation_id IS NOT NULL) || ' on a technology or design, ' || count(*) FILTER (WHERE subject_capability_id IS NOT NULL) || ' on a capability, ' || count(*) FILTER (WHERE subject_unresolved) || ' unresolved (history), of ' || count(*) FROM $t")"
done
is "queued or running jobs on unresolved questions" \
   "$(q "SELECT count(*) FROM jobs j JOIN questions q ON q.id = j.question_id WHERE j.status IN ('queued', 'running') AND q.subject_unresolved")" 0

echo "== Design revisions (section 8)"
q "SELECT d.code || ' ' || r.pack_id || ' ' || r.revision || ' ' || r.status FROM design_revisions r JOIN implementations d ON d.id = r.design_id ORDER BY r.pack_id, r.revision"
CP=$(mktemp)
if python3 -I "$REPO/packs/check_packs.py" --api="$API" "$REPO/packs" > "$CP" 2>&1; then
  ok "check_packs --api: $(tail -1 "$CP")"
else
  bad "check_packs --api"; cat "$CP"
fi
rm -f "$CP"

echo "== The database refuses (sections 1-5, rolled back)"
OUT=$(docker exec -i "$PG" psql -q -At -U "$U" -d "$DB" -v ON_ERROR_STOP=1 2>&1 <<'SQL'
BEGIN;
DO $$
DECLARE
    pump BIGINT; sealed BIGINT; seal BIGINT; wb BIGINT; sh BIGINT; rope BIGINT; rope_design BIGINT;
    cap BIGINT; orphan BIGINT;
BEGIN
    SELECT id, capability_id INTO pump, cap FROM implementations WHERE code = 'centrifugal-pump';
    SELECT id INTO sealed FROM implementations WHERE code = 'centrifugal-pump-sealed';
    SELECT id INTO seal FROM implementations WHERE code = 'mechanical-shaft-seal';
    SELECT id INTO wb FROM implementations WHERE code = 'ac-bp-wb';
    SELECT id INTO sh FROM implementations WHERE code = 'ac-bp-sh';
    SELECT id INTO rope FROM implementations WHERE code = 'rope-pump';
    SELECT id INTO rope_design FROM implementations WHERE code = 'rope-pump-practica-irc';
    SELECT p.id INTO orphan FROM projects p
    WHERE p.capability_id IS NULL AND project_subject(p.id) IS NULL ORDER BY p.id LIMIT 1;
    IF num_nulls(pump, sealed, seal, wb, sh, rope, rope_design) > 0 THEN
        RAISE NOTICE 'FAIL  the phase 8 records are missing: run p8_graph.py --apply first';
        RETURN;
    END IF;

    BEGIN
        INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind)
        VALUES ('p8-accept-a', cap, 'p8 accept a', 'other', 'phase 8 acceptance', 'design');
        RAISE NOTICE 'FAIL  stored: a design without a technology';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a design without a technology';
    END;
    BEGIN
        INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind, technology_id)
        VALUES ('p8-accept-b', cap, 'p8 accept b', 'other', 'phase 8 acceptance', 'technology', pump);
        RAISE NOTICE 'FAIL  stored: a technology that names a technology';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a technology that names a technology';
    END;
    BEGIN
        INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind, technology_id)
        VALUES ('p8-accept-c', cap, 'p8 accept c', 'other', 'phase 8 acceptance', 'design', rope_design);
        RAISE NOTICE 'FAIL  stored: a design of a design';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a design of a design';
    END;
    BEGIN
        UPDATE implementations SET parent_id = sealed WHERE id = pump;
        RAISE NOTICE 'FAIL  stored: a specialisation cycle';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a specialisation cycle';
    END;
    BEGIN
        UPDATE implementations SET parent_id = pump WHERE id = wb;
        RAISE NOTICE 'FAIL  stored: a design that specialises a technology';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a design that specialises a technology';
    END;
    BEGIN
        UPDATE implementations SET kind = 'design', technology_id = pump WHERE id = rope;
        RAISE NOTICE 'FAIL  stored: a realised technology turned into a design';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a realised technology turned into a design';
    END;
    BEGIN
        INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind)
        VALUES ('p8-accept-g', cap, 'CENTRIFUGAL PUMPS', 'other', 'phase 8 acceptance', 'technology');
        RAISE NOTICE 'FAIL  stored: a second technology with the same name';
    EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'ok    refused: a second technology with the same name';
    END;
    BEGIN
        INSERT INTO technology_relations (technology_id, related_id, kind) VALUES (pump, wb, 'enabled-by');
        RAISE NOTICE 'FAIL  stored: a relation to a design';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a relation to a design';
    END;
    BEGIN
        INSERT INTO technology_relations (technology_id, related_id, kind) VALUES (seal, sealed, 'composed-of');
        RAISE NOTICE 'FAIL  stored: a composition cycle';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a composition cycle';
    END;
    BEGIN
        INSERT INTO technology_relations (technology_id, related_id, kind, state)
        VALUES (pump, seal, 'alternative-to', 'SUPPORTED');
        RAISE NOTICE 'FAIL  stored: a SUPPORTED relation without a source';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a SUPPORTED relation without a source';
    END;
    IF orphan IS NULL THEN
        RAISE NOTICE 'skip  a question with no subject: every project has a graph record';
    ELSE
        BEGIN
            INSERT INTO questions (project_id, question) VALUES (orphan, 'phase 8 acceptance: no subject');
            RAISE NOTICE 'FAIL  stored: a question with no technical subject';
        EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a question with no technical subject';
        END;
    END IF;
    BEGIN
        INSERT INTO design_revisions (design_id, pack_id, revision, manifest_path, manifest_sha256)
        VALUES (pump, 'AC-BP-ZZ', 'A', 'packs/AC-BP-ZZ/A/manifest.json', repeat('0', 64));
        RAISE NOTICE 'FAIL  stored: a pack revision of a technology';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: a pack revision of a technology';
    END;
    BEGIN
        INSERT INTO design_revisions (design_id, pack_id, revision, manifest_path, manifest_sha256)
        VALUES (sh, 'AC-BP-WB', 'Q', 'packs/AC-BP-WB/Q/manifest.json', repeat('0', 64));
        RAISE NOTICE 'FAIL  stored: one pack under two designs';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'ok    refused: one pack under two designs';
    END;
END $$;
ROLLBACK;
SQL
)
echo "$OUT" | sed 's/^NOTICE:  //'
echo "$OUT" | grep -q "FAIL\|ERROR" && FAIL=1
[ "$(echo "$OUT" | grep -c 'ok    refused')" -ge 12 ] || { echo "FAIL  fewer refusals than expected"; FAIL=1; }

echo "== The authority boundary (section 6)"
code() { curl -s -o /dev/null -w "%{http_code}" -X POST -H 'content-type: application/json' "$@"; }
MAINT='{"origin": "maintainer", "proposed_by": "phase 8 acceptance", "summary": "must be refused"}'
DECIDE='{"decision": "rejected", "note": "phase 8 acceptance"}'
is "maintainer update without the token" "$(code -d "$MAINT" "$API/graph/updates")" 403
is "decision with a wrong token" "$(code -H "X-AC-Maintainer: $(head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n')" -d "$DECIDE" "$API/graph/implementations/0/decision")" 403
is "job recovery without the token" "$(code -d '{"task_id": "x", "output": {}, "recovered_by": "phase 8 acceptance"}' "$API/jobs/0/recover")" 403
if [ -r "$TOKEN" ]; then
  is "decision with the token (no such record)" "$(code -H "X-AC-Maintainer: $(cat "$TOKEN")" -d "$DECIDE" "$API/graph/implementations/0/decision")" 404
else
  bad "the token $TOKEN is not readable here"
fi
if [ "$(id -u)" = 0 ]; then
  H() { sudo -u hermes "$@"; }
  # ac-api-guard (nftables, 2026-12-10) rejects hermes' connections to the API
  # (000); the token refuses what gets through (403).
  echo "ac-api-guard.service: $(systemctl is-active ac-api-guard.service)"
  CIP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' ac-api)
  for URL in "$API" "http://$CIP:8000"; do
    C=$(H curl -s -m 10 -o /dev/null -w "%{http_code}" -X POST -H 'content-type: application/json' -d "$MAINT" "$URL/graph/updates")
    case "$C" in
      000) ok "as hermes: maintainer update to $URL refused by the network guard" ;;
      403) ok "as hermes: maintainer update to $URL refused for want of the token" ;;
      *) bad "as hermes: maintainer update to $URL: $C" ;;
    esac
  done
  H cat "$TOKEN" >/dev/null 2>&1 && bad "hermes can read the token" || ok "hermes cannot read the token"
  H cat "$ENVF" >/dev/null 2>&1 && bad "hermes can read the database password" || ok "hermes cannot read the database password"
  H ls /etc/applied-commons >/dev/null 2>&1 && bad "hermes can list /etc/applied-commons" || ok "hermes cannot list /etc/applied-commons"
  H docker ps >/dev/null 2>&1 && bad "hermes can use docker" || ok "hermes cannot use docker"
  W=$(H find "$REPO" /srv/orchestrator/control-plane /etc/ac-maintainer -writable 2>/dev/null | head -5)
  [ -z "$W" ] && ok "hermes can write none of the deployed code or the token" || bad "hermes can write: $W"
  sudo -l -U hermes 2>&1 | grep -q "not allowed" && ok "hermes has no sudo" || bad "hermes has sudo: $(sudo -l -U hermes 2>&1 | tail -2)"
  is "token file" "$(stat -c '%a %U:%G' "$TOKEN")" "640 root:orchestrator"
  is "token directory" "$(stat -c '%a %U:%G' "$(dirname "$TOKEN")")" "750 root:orchestrator"
  docker exec ac-api test -s /run/secrets/ac-maintainer-token && ok "ac-api has the token" || bad "ac-api has no token"
else
  echo "skip  the checks as hermes: run with sudo on the live host"
fi

[ "$FAIL" = 0 ] && echo "ACCEPTANCE PASS" || echo "ACCEPTANCE FAIL"
exit "$FAIL"
