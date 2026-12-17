-- Undo migration 036 (references and finding provenance). Run only with the
-- code reset to the commit before the closeout, since every deploy re-runs
-- the migrations (035 then restores its own trigger and project_subject):
--   docker exec -i ac-postgres psql -U applied_commons -d applied_commons \
--     -v ON_ERROR_STOP=1 < 036_undo.sql
-- Every reference becomes a design again, including any added after 036.

BEGIN;

UPDATE implementations
SET kind = 'design', revision = nextval('graph_revision'), updated_at = NOW(),
    decision_note = NULLIF(btrim(replace(COALESCE(decision_note, ''),
        'Reclassified from design to reference by migration 036 (2026-12-17): a publication '
        || 'or design tool about its technology, not an engineering design.', '')), '')
WHERE kind = 'reference';

ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_kind_check;
ALTER TABLE implementations ADD CONSTRAINT implementations_kind_check
    CHECK (kind IN ('technology', 'design'));
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_design_technology;
ALTER TABLE implementations ADD CONSTRAINT implementations_design_technology
    CHECK ((kind = 'design') = (technology_id IS NOT NULL));

DROP INDEX IF EXISTS findings_job;
DROP INDEX IF EXISTS findings_subject_implementation;
DROP INDEX IF EXISTS findings_subject_capability;
DROP INDEX IF EXISTS evidence_job;
ALTER TABLE findings DROP COLUMN IF EXISTS job_id;

COMMIT;
