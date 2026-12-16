-- Catalogue project form (controlling instruction 2026-12-15, phase 2; the
-- M2 form field agreed 2026-12-10): what a catalogue project is - a physical
-- design, software, a knowledge source, a generic method, an organisation or
-- a collection (research.FORMS). Research claims and admits form 'software'
-- behind other work; the site labels software and knowledge sources. NULL:
-- not yet classified (research falls back to the former software categories).
-- Idempotent: deploys re-run every migration.
ALTER TABLE projects ADD COLUMN IF NOT EXISTS form TEXT;
ALTER TABLE projects DROP CONSTRAINT IF EXISTS projects_form_check;
ALTER TABLE projects ADD CONSTRAINT projects_form_check CHECK (form IN (
    'hardware', 'software', 'knowledge', 'method', 'organisation', 'collection'));
