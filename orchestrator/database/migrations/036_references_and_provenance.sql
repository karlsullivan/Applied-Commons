-- Final redevelopment closeout (policies/final-redevelopment-closeout.md,
-- approved 2026-12-17).
--
-- 1. Technical reference resources. An implementation is a technology, an
--    engineering design, or a reference: a publication, calculator, design
--    tool or modelling library about a technology. A reference names the
--    technology it is about, as a design does, and is not a design: it has
--    no pack revisions and is never built.
-- 2. The records that are references, not designs (closeout survey
--    2026-12-17), keep their code, decision and evidence.
-- 3. Finding provenance. A finding names the job that stated it, so it
--    carries the sources that job read (evidence rows name their jobs).
--    Rows before this migration are matched exactly: a finding is written
--    in its job's completing transaction, so its created_at is the job's
--    completed_at.
--
-- Idempotent: deploys re-run every migration. Undo: ops/graph/
-- 2026-12-17-closeout/036_undo.sql.

BEGIN;

-- 1. Reference kind ---------------------------------------------------------
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_kind_check;
ALTER TABLE implementations ADD CONSTRAINT implementations_kind_check
    CHECK (kind IN ('technology', 'design', 'reference'));
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_design_technology;
ALTER TABLE implementations ADD CONSTRAINT implementations_design_technology
    CHECK ((kind = 'technology') = (technology_id IS NULL));

CREATE OR REPLACE FUNCTION implementations_type_rules() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.technology_id IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM implementations t WHERE t.id = NEW.technology_id AND t.kind = 'technology') THEN
        RAISE EXCEPTION '% %: % is not a technology', NEW.kind, NEW.code, NEW.technology_id
            USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.parent_id IS NOT NULL THEN
        IF NOT EXISTS (SELECT 1 FROM implementations t
                       WHERE t.id = NEW.parent_id AND t.kind = 'technology') THEN
            RAISE EXCEPTION 'technology %: parent % is not a technology', NEW.code, NEW.parent_id
                USING ERRCODE = 'check_violation';
        END IF;
        IF EXISTS (
            WITH RECURSIVE up(id) AS (
                SELECT NEW.parent_id
                UNION
                SELECT i.parent_id FROM implementations i JOIN up ON i.id = up.id
                WHERE i.parent_id IS NOT NULL)
            SELECT 1 FROM up WHERE id = NEW.id) THEN
            RAISE EXCEPTION 'technology %: parent % would close a cycle', NEW.code, NEW.parent_id
                USING ERRCODE = 'check_violation';
        END IF;
    END IF;
    IF TG_OP = 'UPDATE' AND NEW.kind <> 'technology' AND OLD.kind = 'technology' AND EXISTS (
            SELECT 1 FROM implementations d WHERE d.technology_id = NEW.id OR d.parent_id = NEW.id) THEN
        RAISE EXCEPTION 'technology %: other records realise or specialise it, so it stays a technology',
            NEW.code USING ERRCODE = 'check_violation';
    END IF;
    IF TG_OP = 'UPDATE' AND NEW.kind = 'reference' AND OLD.kind = 'design' AND EXISTS (
            SELECT 1 FROM design_revisions r WHERE r.design_id = NEW.id) THEN
        RAISE EXCEPTION 'design %: it has pack revisions, so it stays a design', NEW.code
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;

-- The record a project stands for: its own graph link, else its live
-- implementation (approved first, a design or reference before a technology).
CREATE OR REPLACE FUNCTION project_subject(p BIGINT) RETURNS BIGINT LANGUAGE sql STABLE AS $$
    SELECT COALESCE(
        (SELECT pr.implementation_id FROM projects pr WHERE pr.id = p),
        (SELECT i.id FROM implementations i WHERE i.project_id = p AND i.status <> 'rejected'
         ORDER BY (i.status = 'approved') DESC, (i.kind <> 'technology') DESC, i.id LIMIT 1))
$$;

-- 2. References -------------------------------------------------------------
UPDATE implementations
SET kind = 'reference', revision = nextval('graph_revision'), updated_at = NOW(),
    decision_note = btrim(COALESCE(decision_note, '') || ' Reclassified from design to '
        || 'reference by migration 036 (2026-12-17): a publication or design tool about its '
        || 'technology, not an engineering design.')
WHERE kind = 'design' AND code IN (
    'aqua-fao-tp589',               -- FAO Technical Paper 589 (publication)
    'aqua-blueprint-design-tools',  -- system design calculators
    'heat-ghedesigner',             -- ground heat exchanger design tool
    'cold-solar-cold-rooms-handbook', -- handbook and LCA design tool
    'design-openstudio',            -- building modelling toolkit
    'sim-modelica-buildings');      -- building modelling library

-- 3. Finding provenance -------------------------------------------------------
ALTER TABLE findings ADD COLUMN IF NOT EXISTS job_id BIGINT REFERENCES jobs(id);
CREATE INDEX IF NOT EXISTS findings_job ON findings (job_id);
UPDATE findings f SET job_id = j.id
FROM jobs j
WHERE f.job_id IS NULL AND j.completed_at = f.created_at
  AND j.project_id IS NOT DISTINCT FROM f.project_id
  AND j.question_id IS NOT DISTINCT FROM f.question_id
  AND (SELECT count(*) FROM jobs k WHERE k.completed_at = f.created_at
       AND k.project_id IS NOT DISTINCT FROM f.project_id
       AND k.question_id IS NOT DISTINCT FROM f.question_id) = 1;
CREATE INDEX IF NOT EXISTS findings_subject_implementation ON findings (subject_implementation_id);
CREATE INDEX IF NOT EXISTS findings_subject_capability ON findings (subject_capability_id);
CREATE INDEX IF NOT EXISTS evidence_job ON evidence ((metadata->>'job_id'));

COMMIT;
