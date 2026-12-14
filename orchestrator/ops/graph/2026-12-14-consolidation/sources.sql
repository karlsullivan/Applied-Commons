-- Stage 1 consolidation, change set 1 (2026-12-14): duplicate graph sources.
--
-- A source cited first by URL and later under a proper key is held twice.
-- Every claim citing the URL-keyed row moves to the keyed source; the
-- URL-keyed row stays as an alias (bibliographic.alias_of), so a key cited
-- anywhere still resolves and nothing is deleted. Claims that then disagree
-- with the keyed source on the same attribute are listed, not changed.
-- Run again, it finds nothing to do.
--
--   psql -v ON_ERROR_STOP=1 -At -F ' | ' < sources.sql
BEGIN;

CREATE TEMP TABLE pairs ON COMMIT DROP AS
WITH norm AS (
    SELECT id, key, regexp_replace(regexp_replace(regexp_replace(
               lower(btrim(uri)), '^https?://', ''), '^www\.', ''), '/+$', '') AS u
    FROM graph_sources
    WHERE COALESCE(btrim(uri), '') <> '' AND NOT bibliographic ? 'alias_of')
SELECT d.id AS dup_id, d.key AS dup_key, k.id AS keep_id, k.key AS keep_key
FROM norm d JOIN norm k ON k.u = d.u AND k.id <> d.id
WHERE d.key ~ '^https?://' AND k.key !~ '^https?://';

DO $$
BEGIN
    IF (SELECT count(*) <> count(DISTINCT dup_id) FROM pairs) THEN
        RAISE EXCEPTION 'a URL-keyed source has more than one keyed twin';
    END IF;
END $$;

SELECT 'pairs', count(*) FROM pairs;

-- Claims that will sit beside a different value from the same source.
SELECT 'conflict', a.subject_type, COALESCE(n.code, c.code, i.code), a.attribute,
       b.value::text AS keyed, a.value::text AS was_url_keyed, p.keep_key
FROM pairs p
JOIN graph_assessments a ON a.source_id = p.dup_id
JOIN graph_assessments b ON b.source_id = p.keep_id AND b.subject_type = a.subject_type
     AND b.subject_id = a.subject_id AND b.attribute = a.attribute AND b.value <> a.value
LEFT JOIN needs n ON a.subject_type = 'need' AND n.id = a.subject_id
LEFT JOIN capabilities c ON a.subject_type = 'capability' AND c.id = a.subject_id
LEFT JOIN implementations i ON a.subject_type = 'implementation' AND i.id = a.subject_id
ORDER BY 2, 3, 4;

WITH moved AS (
    UPDATE graph_assessments a SET source_id = p.keep_id, revision = nextval('graph_revision')
    FROM pairs p WHERE a.source_id = p.dup_id RETURNING 1)
SELECT 'assessments moved', count(*) FROM moved;
WITH moved AS (
    UPDATE capability_links l SET source_id = p.keep_id, revision = nextval('graph_revision')
    FROM pairs p WHERE l.source_id = p.dup_id RETURNING 1)
SELECT 'links moved', count(*) FROM moved;
WITH moved AS (
    UPDATE capability_dependencies d SET source_id = p.keep_id, revision = nextval('graph_revision')
    FROM pairs p WHERE d.source_id = p.dup_id RETURNING 1)
SELECT 'dependencies moved', count(*) FROM moved;
WITH marked AS (
    UPDATE graph_sources s SET bibliographic = s.bibliographic || jsonb_build_object('alias_of', p.keep_key)
    FROM pairs p WHERE s.id = p.dup_id RETURNING 1)
SELECT 'aliases marked', count(*) FROM marked;

SELECT 'claims citing an alias', count(*) FROM graph_assessments a
JOIN graph_sources s ON s.id = a.source_id WHERE s.bibliographic ? 'alias_of';

COMMIT;
