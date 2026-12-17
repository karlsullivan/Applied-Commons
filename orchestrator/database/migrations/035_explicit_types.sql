-- Database architecture correction (controlling instruction phase 8;
-- policies/database-architecture-correction.md, approved 2026-12-17).
--
-- 1. Record kind. An implementation is a technology or an engineering
--    design, stated in `kind`, never read from an empty technology_id. A
--    design names the technology it realises; a technology names none.
-- 2. Specialisation. A technology may name the technology it specialises
--    (parent_id), to any depth, never a design and never in a cycle. Typed
--    relations between technologies are rows of technology_relations.
-- 3. Canonical identity. Codes were unique already; no two live technologies
--    share a name either.
-- 4. Research subject. A question or finding names the capability,
--    technology or design it is about. Rows written before this migration
--    whose project has no graph record keep subject_unresolved (history).
--    A project's stored category is history; what research serves is
--    derived from capability_serves.
-- 5. Design revisions. The pack revisions of an engineering design: pack id,
--    revision, manifest path and hash. The files stay in the AC repository.
-- 6. The rope pump. rope-pump keeps its code, approval and evidence as the
--    technology; the Practica Foundation / IRC design its catalogue project
--    describes becomes a design of it.
--
-- Idempotent: deploys re-run every migration. Undo: ops/graph/
-- 2026-12-17-phase8/035_undo.sql.

BEGIN;

-- 1. Record kind ------------------------------------------------------------
ALTER TABLE implementations ADD COLUMN IF NOT EXISTS kind TEXT;
UPDATE implementations SET kind = CASE WHEN technology_id IS NULL THEN 'technology' ELSE 'design' END
WHERE kind IS NULL;
ALTER TABLE implementations ALTER COLUMN kind SET NOT NULL;
-- Migration 036 adds the kind 'reference' (named, like a design, by its
-- technology). It is listed here too because every deploy re-runs this file
-- after 036 has run.
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_kind_check;
ALTER TABLE implementations ADD CONSTRAINT implementations_kind_check
    CHECK (kind IN ('technology', 'design', 'reference'));
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_design_technology;
ALTER TABLE implementations ADD CONSTRAINT implementations_design_technology
    CHECK ((kind = 'technology') = (technology_id IS NULL));

-- 2. Specialisation ----------------------------------------------------------
ALTER TABLE implementations ADD COLUMN IF NOT EXISTS parent_id BIGINT REFERENCES implementations(id);
CREATE INDEX IF NOT EXISTS implementations_parent ON implementations (parent_id);
ALTER TABLE implementations DROP CONSTRAINT IF EXISTS implementations_parent_check;
ALTER TABLE implementations ADD CONSTRAINT implementations_parent_check
    CHECK (parent_id IS NULL OR (kind = 'technology' AND parent_id <> id));

CREATE OR REPLACE FUNCTION implementations_type_rules() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.technology_id IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM implementations t WHERE t.id = NEW.technology_id AND t.kind = 'technology') THEN
        RAISE EXCEPTION 'design %: % is not a technology', NEW.code, NEW.technology_id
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
    IF TG_OP = 'UPDATE' AND NEW.kind = 'design' AND OLD.kind = 'technology' AND EXISTS (
            SELECT 1 FROM implementations d WHERE d.technology_id = NEW.id OR d.parent_id = NEW.id) THEN
        RAISE EXCEPTION 'technology %: other records realise or specialise it, so it stays a technology',
            NEW.code USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS implementations_type_rules ON implementations;
CREATE TRIGGER implementations_type_rules
    BEFORE INSERT OR UPDATE OF kind, technology_id, parent_id ON implementations
    FOR EACH ROW EXECUTE FUNCTION implementations_type_rules();

-- Typed relations between technologies. Like links and dependencies, a
-- relation is a claim with an evidence state; the maintainer can reject it.
CREATE TABLE IF NOT EXISTS technology_relations (
    id BIGSERIAL PRIMARY KEY,
    technology_id BIGINT NOT NULL REFERENCES implementations(id),
    related_id BIGINT NOT NULL REFERENCES implementations(id),
    kind TEXT NOT NULL CHECK (kind IN ('composed-of', 'enabled-by', 'alternative-to',
                                       'manufactured-with', 'maintained-with')),
    note TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL DEFAULT 'INFERRED'
        CHECK (state IN ('SUPPORTED', 'INFERRED', 'UNKNOWN', 'CONFLICTED')),
    source_id BIGINT REFERENCES graph_sources(id),
    locator TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'rejected')),
    update_id BIGINT REFERENCES graph_updates(id),
    revision BIGINT NOT NULL DEFAULT nextval('graph_revision'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (technology_id, related_id, kind),
    CHECK (technology_id <> related_id),
    CHECK (state <> 'SUPPORTED' OR source_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS technology_relations_related ON technology_relations (related_id);

CREATE OR REPLACE FUNCTION technology_relations_rules() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF (SELECT count(*) FROM implementations t
        WHERE t.id IN (NEW.technology_id, NEW.related_id) AND t.kind = 'technology') <> 2 THEN
        RAISE EXCEPTION 'relation %: both ends must be technologies', NEW.kind
            USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.kind = 'composed-of' AND NEW.status = 'active' AND EXISTS (
        WITH RECURSIVE down(id) AS (
            SELECT NEW.related_id
            UNION
            SELECT r.related_id FROM technology_relations r JOIN down ON r.technology_id = down.id
            WHERE r.kind = 'composed-of' AND r.status = 'active' AND r.id IS DISTINCT FROM NEW.id)
        SELECT 1 FROM down WHERE id = NEW.technology_id) THEN
        RAISE EXCEPTION 'relation composed-of: a technology cannot contain itself'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS technology_relations_rules ON technology_relations;
CREATE TRIGGER technology_relations_rules
    BEFORE INSERT OR UPDATE ON technology_relations
    FOR EACH ROW EXECUTE FUNCTION technology_relations_rules();

-- 3. Canonical identity -------------------------------------------------------
CREATE UNIQUE INDEX IF NOT EXISTS implementations_technology_name
    ON implementations (lower(name)) WHERE kind = 'technology' AND status <> 'rejected';

-- 6. The rope pump (before research subjects are derived from projects) -------
INSERT INTO implementations (code, capability_id, name, description, pathway, role, project_id,
                             bootstrap_min, bootstrap_max, licence_class, safety_critical,
                             status, proposed_by, kind, technology_id)
SELECT 'rope-pump-practica-irc', t.capability_id, left(p.name, 200),
       'The rope pump design by the Practica Foundation and IRC, catalogue project ' || p.id
       || '. Its technology is the rope and washer pump (rope-pump).',
       t.pathway, 'candidate_implementation', p.id, t.bootstrap_min, t.bootstrap_max,
       t.licence_class, t.safety_critical, 'candidate',
       'database architecture correction 2026-12-17 (migration 035)', 'design', t.id
FROM implementations t JOIN projects p ON p.id = t.project_id
WHERE t.code = 'rope-pump' AND t.kind = 'technology'
  AND p.code = 'c147-rope-pump-practica-foundation-irc-design'
ON CONFLICT (code) DO NOTHING;
UPDATE implementations t
SET project_id = NULL, revision = nextval('graph_revision'), updated_at = NOW(),
    decision_note = btrim(COALESCE(t.decision_note, '') || ' Catalogue project ' || t.project_id
        || ' moved to its design rope-pump-practica-irc by migration 035 (2026-12-17); '
        || 'this record is the technology.')
WHERE t.code = 'rope-pump' AND t.project_id IS NOT NULL
  AND EXISTS (SELECT 1 FROM implementations d WHERE d.code = 'rope-pump-practica-irc'
              AND d.project_id = t.project_id);

-- 4. Research subject ---------------------------------------------------------
-- The technical record a project stands for: its own graph link, else its
-- live implementation (approved first, a design before a technology).
CREATE OR REPLACE FUNCTION project_subject(p BIGINT) RETURNS BIGINT LANGUAGE sql STABLE AS $$
    SELECT COALESCE(
        (SELECT pr.implementation_id FROM projects pr WHERE pr.id = p),
        (SELECT i.id FROM implementations i WHERE i.project_id = p AND i.status <> 'rejected'
         ORDER BY (i.status = 'approved') DESC, (i.kind = 'design') DESC, i.id LIMIT 1))
$$;

ALTER TABLE questions ADD COLUMN IF NOT EXISTS subject_capability_id BIGINT REFERENCES capabilities(id);
ALTER TABLE questions ADD COLUMN IF NOT EXISTS subject_implementation_id BIGINT REFERENCES implementations(id);
ALTER TABLE questions ADD COLUMN IF NOT EXISTS subject_unresolved BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE findings ADD COLUMN IF NOT EXISTS subject_capability_id BIGINT REFERENCES capabilities(id);
ALTER TABLE findings ADD COLUMN IF NOT EXISTS subject_implementation_id BIGINT REFERENCES implementations(id);
ALTER TABLE findings ADD COLUMN IF NOT EXISTS subject_unresolved BOOLEAN NOT NULL DEFAULT false;

-- Rows without a subject take their project's (or question's). Each deploy
-- tries again, so history resolves once its project gains a graph record;
-- what has none stays unresolved.
UPDATE questions q SET subject_implementation_id = s.impl, subject_unresolved = false
FROM (SELECT id, project_subject(project_id) AS impl FROM questions
      WHERE subject_implementation_id IS NULL AND subject_capability_id IS NULL) s
WHERE s.id = q.id AND s.impl IS NOT NULL;
UPDATE questions q SET subject_capability_id = p.capability_id, subject_unresolved = false
FROM projects p WHERE p.id = q.project_id AND p.capability_id IS NOT NULL
  AND q.subject_implementation_id IS NULL AND q.subject_capability_id IS NULL;
UPDATE questions SET subject_unresolved = true
WHERE subject_implementation_id IS NULL AND subject_capability_id IS NULL AND NOT subject_unresolved;

UPDATE findings f SET subject_implementation_id = q.subject_implementation_id,
                      subject_capability_id = q.subject_capability_id, subject_unresolved = false
FROM questions q WHERE q.id = f.question_id AND NOT q.subject_unresolved
  AND f.subject_implementation_id IS NULL AND f.subject_capability_id IS NULL;
UPDATE findings f SET subject_implementation_id = s.impl, subject_unresolved = false
FROM (SELECT id, project_subject(project_id) AS impl FROM findings
      WHERE subject_implementation_id IS NULL AND subject_capability_id IS NULL) s
WHERE s.id = f.id AND s.impl IS NOT NULL;
UPDATE findings f SET subject_capability_id = p.capability_id, subject_unresolved = false
FROM projects p WHERE p.id = f.project_id AND p.capability_id IS NOT NULL
  AND f.subject_implementation_id IS NULL AND f.subject_capability_id IS NULL;
UPDATE findings SET subject_unresolved = true
WHERE subject_implementation_id IS NULL AND subject_capability_id IS NULL AND NOT subject_unresolved;

ALTER TABLE questions DROP CONSTRAINT IF EXISTS questions_subject_check;
ALTER TABLE questions ADD CONSTRAINT questions_subject_check CHECK (
    num_nonnulls(subject_capability_id, subject_implementation_id)
    = CASE WHEN subject_unresolved THEN 0 ELSE 1 END);
ALTER TABLE findings DROP CONSTRAINT IF EXISTS findings_subject_check;
ALTER TABLE findings ADD CONSTRAINT findings_subject_check CHECK (
    num_nonnulls(subject_capability_id, subject_implementation_id)
    = CASE WHEN subject_unresolved THEN 0 ELSE 1 END);

-- A new question or finding takes its question's or project's subject when
-- it names none; one that can have none is refused by the check above.
CREATE OR REPLACE FUNCTION research_subject() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    cap BIGINT;
    impl BIGINT;
BEGIN
    IF NEW.subject_capability_id IS NULL AND NEW.subject_implementation_id IS NULL
       AND NOT NEW.subject_unresolved THEN
        IF TG_TABLE_NAME = 'findings' THEN
            IF NEW.question_id IS NOT NULL THEN
                SELECT q.subject_capability_id, q.subject_implementation_id INTO cap, impl
                FROM questions q WHERE q.id = NEW.question_id;
            END IF;
        END IF;
        IF cap IS NULL AND impl IS NULL AND NEW.project_id IS NOT NULL THEN
            impl := project_subject(NEW.project_id);
            IF impl IS NULL THEN
                SELECT p.capability_id INTO cap FROM projects p WHERE p.id = NEW.project_id;
            END IF;
        END IF;
        NEW.subject_capability_id := cap;
        NEW.subject_implementation_id := impl;
    END IF;
    RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS questions_subject ON questions;
CREATE TRIGGER questions_subject BEFORE INSERT ON questions
    FOR EACH ROW EXECUTE FUNCTION research_subject();
DROP TRIGGER IF EXISTS findings_subject ON findings;
CREATE TRIGGER findings_subject BEFORE INSERT ON findings
    FOR EACH ROW EXECUTE FUNCTION research_subject();

-- What a capability serves, from the canonical relationships: the approved
-- maps it is a node of, and its active links.
CREATE OR REPLACE VIEW capability_serves AS
SELECT c.id AS capability_id, n.category_id, n.id AS need_id, 'map'::text AS basis
FROM capabilities c
JOIN needs n ON n.status = 'approved' AND n.map IS NOT NULL
 AND n.map->'nodes' @> jsonb_build_array(jsonb_build_object('capability', c.code))
UNION
SELECT l.capability_id, l.category_id, l.need_id, 'link'::text
FROM capability_links l WHERE l.status = 'active';

-- A project's category assignment stays where it is, as history.
COMMENT ON COLUMN projects.category_id IS
    'History: the category a project was found or filed under. What a project serves is derived from its graph record (capability_serves).';

-- 5. Design revisions -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS design_revisions (
    id BIGSERIAL PRIMARY KEY,
    design_id BIGINT NOT NULL REFERENCES implementations(id),
    pack_id TEXT NOT NULL CHECK (pack_id ~ '^AC-BP-[A-Z0-9][A-Z0-9-]{0,39}$'),
    revision TEXT NOT NULL CHECK (revision ~ '^[A-Z]{1,3}$'),
    manifest_path TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$'),
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'released', 'superseded', 'withdrawn')),
    note TEXT NOT NULL DEFAULT '',
    update_id BIGINT REFERENCES graph_updates(id),
    revision_seq BIGINT NOT NULL DEFAULT nextval('graph_revision'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (pack_id, revision)
);
CREATE INDEX IF NOT EXISTS design_revisions_design ON design_revisions (design_id);

CREATE OR REPLACE FUNCTION design_revisions_rules() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM implementations d WHERE d.id = NEW.design_id AND d.kind = 'design') THEN
        RAISE EXCEPTION 'pack % revision %: % is not an engineering design',
            NEW.pack_id, NEW.revision, NEW.design_id USING ERRCODE = 'check_violation';
    END IF;
    IF EXISTS (SELECT 1 FROM design_revisions r WHERE r.pack_id = NEW.pack_id
               AND r.design_id <> NEW.design_id AND r.id IS DISTINCT FROM NEW.id) THEN
        RAISE EXCEPTION 'pack % belongs to another design', NEW.pack_id
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS design_revisions_rules ON design_revisions;
CREATE TRIGGER design_revisions_rules BEFORE INSERT OR UPDATE ON design_revisions
    FOR EACH ROW EXECUTE FUNCTION design_revisions_rules();

COMMIT;
