-- Independent reviews of engineering pack revisions (development
-- instruction Rev 2, section 8; maintainer decision 2026-12-10). A pack
-- revision lives in the repository as files with a manifest of hashes; a
-- review is stored against the manifest hash it read, so a changed pack
-- needs a new review. A review recommends; it grants no maturity and
-- releases nothing. Additive: no existing table changes.

CREATE TABLE IF NOT EXISTS pack_reviews (
    id BIGSERIAL PRIMARY KEY,
    pack_id TEXT NOT NULL,
    revision TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL,
    job_id BIGINT REFERENCES jobs(id),
    reviewer TEXT NOT NULL,
    recommendation TEXT NOT NULL CHECK (recommendation IN ('approve', 'revise', 'reject')),
    summary TEXT NOT NULL,
    findings JSONB NOT NULL DEFAULT '[]'::jsonb,
    checked JSONB NOT NULL DEFAULT '[]'::jsonb,
    unchecked JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS pack_reviews_pack
    ON pack_reviews (pack_id, revision, created_at DESC);
