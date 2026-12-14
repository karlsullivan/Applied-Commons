-- Semantic consolidation (maintainer instruction 2026-12-14, section 2):
-- Need -> Capability map -> Capability -> Technology -> Engineering project.
--
-- A technology is an implementation of a functional capability with no
-- technology of its own: a technical method (gas metal arc welding, solar
-- PV). An implementation that names a technology realises it: an
-- engineering design, a commercial product or a design tool. A technology
-- serves other capabilities through their routes (capabilities.routes
-- implementation), so the graph stays many-to-many.
-- Idempotent: deploys re-run every migration.
ALTER TABLE implementations ADD COLUMN IF NOT EXISTS technology_id BIGINT
    REFERENCES implementations(id);
CREATE INDEX IF NOT EXISTS implementations_technology ON implementations (technology_id);
