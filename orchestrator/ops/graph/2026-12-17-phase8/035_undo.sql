-- Undo migration 035 (explicit types). Run only with the code reset to the
-- commit before phase 8, since every deploy re-runs the migrations:
--   docker exec -i ac-postgres psql -U applied_commons -d applied_commons \
--     -v ON_ERROR_STOP=1 < 035_undo.sql
-- Run p8_graph.py --rollback first if the phase 8 data was applied.
-- Records added after 035 keep their rows; their kind, parent, relations,
-- research subjects and design revisions go with the columns and tables.

BEGIN;

DROP TRIGGER IF EXISTS questions_subject ON questions;
DROP TRIGGER IF EXISTS findings_subject ON findings;
DROP FUNCTION IF EXISTS research_subject();
ALTER TABLE questions DROP CONSTRAINT IF EXISTS questions_subject_check;
ALTER TABLE findings DROP CONSTRAINT IF EXISTS findings_subject_check;
ALTER TABLE questions DROP COLUMN IF EXISTS subject_capability_id,
                      DROP COLUMN IF EXISTS subject_implementation_id,
                      DROP COLUMN IF EXISTS subject_unresolved;
ALTER TABLE findings DROP COLUMN IF EXISTS subject_capability_id,
                     DROP COLUMN IF EXISTS subject_implementation_id,
                     DROP COLUMN IF EXISTS subject_unresolved;
DROP VIEW IF EXISTS capability_serves;
COMMENT ON COLUMN projects.category_id IS NULL;

DROP TABLE IF EXISTS design_revisions;
DROP FUNCTION IF EXISTS design_revisions_rules();
DROP TABLE IF EXISTS technology_relations;
DROP FUNCTION IF EXISTS technology_relations_rules();

-- The rope pump: the technology takes its catalogue project back.
UPDATE implementations t
SET project_id = d.project_id, revision = nextval('graph_revision'), updated_at = NOW(),
    decision_note = btrim(replace(COALESCE(t.decision_note, ''),
        ' Catalogue project ' || d.project_id || ' moved to its design rope-pump-practica-irc '
        || 'by migration 035 (2026-12-17); this record is the technology.', ''))
FROM implementations d
WHERE t.code = 'rope-pump' AND d.code = 'rope-pump-practica-irc' AND t.project_id IS NULL;
DO $$
BEGIN
    DELETE FROM implementations WHERE code = 'rope-pump-practica-irc';
EXCEPTION WHEN foreign_key_violation THEN
    -- A project links it: keep the row, out of use.
    UPDATE implementations SET project_id = NULL, status = 'rejected',
        decision_note = 'Migration 035 undone: kept as rejected because a project links it.'
    WHERE code = 'rope-pump-practica-irc';
END $$;

DROP INDEX IF EXISTS implementations_technology_name;
DROP TRIGGER IF EXISTS implementations_type_rules ON implementations;
DROP FUNCTION IF EXISTS implementations_type_rules();
DROP FUNCTION IF EXISTS project_subject(BIGINT);
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_parent_check,
                            DROP CONSTRAINT IF EXISTS implementations_design_technology,
                            DROP CONSTRAINT IF EXISTS implementations_kind_check;
DROP INDEX IF EXISTS implementations_parent;
ALTER TABLE implementations DROP COLUMN IF EXISTS parent_id,
                            DROP COLUMN IF EXISTS kind;

COMMIT;
