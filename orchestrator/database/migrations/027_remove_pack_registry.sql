-- The pack registry deployed as 027_pack_registry.sql on 2026-12-12 is
-- removed (maintainer decision 2026-12-12): it duplicated the pack
-- manifest, which keeps the package maturity.
DROP TABLE IF EXISTS pack_library_records;
DROP TABLE IF EXISTS pack_capabilities;
DROP TABLE IF EXISTS pack_revisions;
