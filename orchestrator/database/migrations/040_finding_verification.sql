-- Finding-level verification (maintainer 2026-12-27): per finding, what a verification job found:
-- its status, the source and the location in it, the quoted passage, limitations or contradicting
-- sources, the reviewer and the date. A responding address alone is not support.
ALTER TABLE findings ADD COLUMN IF NOT EXISTS verification JSONB;
