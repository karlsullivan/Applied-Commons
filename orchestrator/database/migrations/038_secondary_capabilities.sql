-- Secondary capabilities (maintainer 2026-12-22). A technology is filed under one
-- capability, the outcome it provides first; it may directly provide others (a
-- heat exchanger in ventilation also transfers heat). Like a relation between
-- technologies, each is a claim with an evidence state that the maintainer can
-- reject. Re-run at every deploy: it only creates what is missing.
CREATE TABLE IF NOT EXISTS technology_capabilities (
    id BIGSERIAL PRIMARY KEY,
    technology_id BIGINT NOT NULL REFERENCES implementations(id),
    capability_id BIGINT NOT NULL REFERENCES capabilities(id),
    note TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL DEFAULT 'INFERRED'
        CHECK (state IN ('SUPPORTED', 'INFERRED', 'UNKNOWN', 'CONFLICTED')),
    source_id BIGINT REFERENCES graph_sources(id),
    locator TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'rejected')),
    update_id BIGINT REFERENCES graph_updates(id),
    revision BIGINT NOT NULL DEFAULT nextval('graph_revision'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (technology_id, capability_id),
    CHECK (state <> 'SUPPORTED' OR source_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS technology_capabilities_capability ON technology_capabilities (capability_id);
