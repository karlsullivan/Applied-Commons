-- Stage 1 consolidation, step 4 (2026-12-14): research against consolidated knowledge.
--
-- What the merge endpoint and task closing now do, applied to what is left
-- from before: unanswered questions without findings on merged projects go
-- to the survivor (candidates until it is admitted), recorded as a decision
-- on the merged project; queued research jobs on closed library tasks are
-- not run. Run again, it finds nothing to do.
--
--   psql -v ON_ERROR_STOP=1 -At -F ' | ' < reconcile.sql
BEGIN;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM projects p JOIN projects k ON k.id = p.merged_into
               WHERE p.status = 'merged' AND k.merged_into IS NOT NULL) THEN
        RAISE EXCEPTION 'a survivor is itself merged';
    END IF;
END $$;

CREATE TEMP TABLE moved ON COMMIT DROP AS
WITH m AS (
    UPDATE questions q
    SET project_id = k.id, status = CASE WHEN k.status = 'active' THEN 'open' ELSE 'candidate' END
    FROM projects p JOIN projects k ON k.id = p.merged_into
    WHERE q.project_id = p.id AND p.status = 'merged' AND q.status IN ('candidate', 'open')
      AND NOT EXISTS (SELECT 1 FROM findings f WHERE f.question_id = q.id)
    RETURNING q.id, q.status, p.id AS dup, k.id AS keep)
SELECT * FROM m;

INSERT INTO decisions (project_id, decision, rationale, author, policy_revision)
SELECT dup, 'merge',
       'questions ' || string_agg(id::text, ', ' ORDER BY id) || ' moved to #' || keep
       || ' (Stage 1 consolidation 2026-12-14)',
       'Claude Code (claude-opus-5-5), Stage 1 consolidation',
       'project-selection 2026-10-06 (rubric v1 admission, need briefs, go/no-go review, build packs)'
FROM moved GROUP BY dup, keep;

SELECT 'questions moved', dup, keep, count(*), string_agg(DISTINCT status, ',')
FROM moved GROUP BY dup, keep ORDER BY dup;

WITH s AS (
    UPDATE jobs j SET status = 'failed', error = 'task ' || t.status, completed_at = NOW(),
                      lease_until = NULL
    FROM library_tasks t
    WHERE j.job_type = 'library-research' AND j.status = 'queued'
      AND j.unit_key = 'library-research:' || t.key AND t.status <> 'open'
    RETURNING j.id, t.key, t.status)
SELECT 'job stopped', id, key, status FROM s ORDER BY key;

SELECT 'unanswered questions on merged projects', count(*) FROM questions q
JOIN projects p ON p.id = q.project_id
WHERE p.status = 'merged' AND q.status IN ('candidate', 'open');
SELECT 'queued research jobs on closed tasks', count(*) FROM jobs j
JOIN library_tasks t ON j.unit_key = 'library-research:' || t.key
WHERE j.status = 'queued' AND t.status <> 'open';

COMMIT;
