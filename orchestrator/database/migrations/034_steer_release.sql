-- Maintainer steer 'release' (controlling instruction 2026-12-15, section 9):
-- a parked project becomes a candidate again; assessment, admission and
-- reviews count only what came after the release decision.
-- Idempotent: deploys re-run every migration.
ALTER TABLE projects DROP CONSTRAINT IF EXISTS projects_steer_check;
ALTER TABLE projects ADD CONSTRAINT projects_steer_check
    CHECK (steer IN ('build', 'park', 'release'));
