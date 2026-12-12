-- The pack registry (development instruction Rev 2, M2; maintainer
-- decisions 2026-12-12). A pack revision in the repository is registered
-- from its manifest, linked to the need, capabilities and library records it
-- serves, and carries the package maturity the maintainer granted. A level
-- of 4 or more is granted only against a passing check report and an
-- approving independent review of the same manifest. Additive: no existing
-- table changes.

CREATE TABLE IF NOT EXISTS pack_revisions (
    id BIGSERIAL PRIMARY KEY,
    pack_id TEXT NOT NULL,
    revision TEXT NOT NULL,
    title TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL,
    manifest JSONB NOT NULL,
    commit_sha TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    need_id BIGINT REFERENCES needs(id),
    check_passed BOOLEAN NOT NULL,
    check_report JSONB NOT NULL,
    maturity_claimed SMALLINT CHECK (maturity_claimed BETWEEN 0 AND 7),
    maturity_granted SMALLINT CHECK (maturity_granted BETWEEN 0 AND 7),
    prototype_approved BOOLEAN NOT NULL DEFAULT false,
    granted_by TEXT,
    granted_at TIMESTAMPTZ,
    grant_review_id BIGINT REFERENCES pack_reviews(id),
    grant_note TEXT NOT NULL DEFAULT '',
    grant_evidence JSONB NOT NULL DEFAULT '[]'::jsonb,
    registered_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (pack_id, revision)
);

CREATE TABLE IF NOT EXISTS pack_capabilities (
    pack_revision_id BIGINT NOT NULL REFERENCES pack_revisions(id) ON DELETE CASCADE,
    capability_id BIGINT NOT NULL REFERENCES capabilities(id) ON DELETE CASCADE,
    PRIMARY KEY (pack_revision_id, capability_id)
);
CREATE INDEX IF NOT EXISTS pack_capabilities_capability ON pack_capabilities (capability_id);

CREATE TABLE IF NOT EXISTS pack_library_records (
    pack_revision_id BIGINT NOT NULL REFERENCES pack_revisions(id) ON DELETE CASCADE,
    record_id BIGINT NOT NULL REFERENCES library_records(id) ON DELETE CASCADE,
    PRIMARY KEY (pack_revision_id, record_id)
);
CREATE INDEX IF NOT EXISTS pack_library_records_record ON pack_library_records (record_id);
