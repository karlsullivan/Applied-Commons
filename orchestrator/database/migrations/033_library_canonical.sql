-- Means-of-production library integration (controlling instruction
-- 2026-12-15, section 5): a library record can resolve to a graph
-- implementation (a technology or design), as it already can to a
-- capability or catalogue project. Idempotent: deploys re-run every migration.
ALTER TABLE library_links DROP CONSTRAINT IF EXISTS library_links_target_type_check;
ALTER TABLE library_links ADD CONSTRAINT library_links_target_type_check CHECK (target_type IN (
    'project', 'capability', 'category', 'graph-source', 'module', 'standard', 'implementation'));
