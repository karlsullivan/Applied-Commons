-- Counts before and after Stage 1 consolidation change set 1.
--   psql -At -F ' | ' < counts.sql
WITH norm AS (
    SELECT id, key, bibliographic ? 'alias_of' AS alias,
           regexp_replace(regexp_replace(regexp_replace(
               lower(btrim(uri)), '^https?://', ''), '^www\.', ''), '/+$', '') AS u
    FROM graph_sources WHERE COALESCE(btrim(uri), '') <> ''),
dup AS (
    SELECT DISTINCT d.id FROM norm d JOIN norm k ON k.u = d.u AND k.id <> d.id
    WHERE d.key ~ '^https?://' AND k.key !~ '^https?://' AND NOT k.alias)
SELECT 'claims citing a duplicate or alias source', count(*) FROM graph_assessments
WHERE source_id IN (SELECT id FROM dup);
SELECT 'graph sources', count(*) FROM graph_sources;
SELECT 'graph source aliases', count(*) FROM graph_sources WHERE bibliographic ? 'alias_of';
SELECT 'graph revision', last_value FROM graph_revision;
SELECT 'projects live', count(*) FROM projects WHERE status <> 'merged';
SELECT 'projects merged', count(*) FROM projects WHERE status = 'merged';
SELECT 'evidence rows', count(*) FROM evidence;
SELECT 'evidence rows repeating a source in its project',
       count(*) - count(DISTINCT (project_id, source_uri)) FROM evidence;
SELECT 'library links ' || r.entity_type || ' -> ' || l.target_type || ' ' || l.status, count(*)
FROM library_links l JOIN library_records r ON r.id = l.record_id GROUP BY 1 ORDER BY 1;
