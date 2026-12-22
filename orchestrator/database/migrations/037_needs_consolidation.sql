-- Needs consolidation (maintainer 2026-12-22): the 18 human needs become 13.
--
--   Shelter and thermal comfort      -> Shelter, comfort and rest             (takes Sleep and rest)
--   Mobility and independence        -> Mobility and accessibility
--   Healthy living environment       -> Environmental integrity
--   Relationships and communication  -> Communication and social connection   (takes Community and participation)
--   Autonomy and self-determination  -> Productive autonomy
--   Learning and competence          -> Learning, knowledge and creativity    (takes Creativity and discovery)
--   Economic and livelihood security and Meaning and purposeful contribution are
--   retired with no successor.
--
-- Nothing is deleted. A retired need keeps its row, id and history (track
-- 'retired', no layer, successor_id where another need takes its records); the
-- records of a merged need move to that need. The projects of Economic and
-- livelihood security are finance and accounting software: they are filed under
-- the technical domain Information, computing and communications, with the
-- earlier need kept as a listing.
--
-- The two capability maps of Economic and livelihood security, the capabilities
-- on no other map, and those capabilities' technologies and designs are archived
-- (rejected, kept) once, when the need is retired. A later decision on any of
-- them is not undone: that block runs only while the need is still a need.
--
-- Idempotent: deploys re-run every migration. 004, 006 and 007 do not seed their
-- categories once 'Healthy living environment' or 'Environmental integrity' exists.

BEGIN;
DROP TABLE IF EXISTS n13_first, n13_rename, n13_retire, n13_move, n13_dest, n13_names, n13_maps, n13_caps, n13_impls;

-- The first run: the need to retire is still a need.
CREATE TEMP TABLE n13_first AS
SELECT 1 AS yes WHERE EXISTS (SELECT 1 FROM need_categories
                              WHERE name = 'Economic and livelihood security' AND track = 'need');

CREATE TEMP TABLE n13_rename (old TEXT PRIMARY KEY, new TEXT NOT NULL, layer SMALLINT NOT NULL, scope TEXT NOT NULL);
INSERT INTO n13_rename VALUES
    ('Shelter and thermal comfort', 'Shelter, comfort and rest', 1,
     'Habitable spaces, weather protection, temperature and humidity control, and the conditions for sleep and rest: bedding, quiet, darkness and ventilation.'),
    ('Mobility and independence', 'Mobility and accessibility', 2,
     'Moving people and goods, and reaching places and essential services, including for people with limited mobility.'),
    ('Healthy living environment', 'Environmental integrity', 2,
     'Keeping the natural systems that support human life: pollution prevention, resource conservation, material recovery, ecological restoration, ecosystem resilience and the protection of soil and waterways.'),
    ('Relationships and communication', 'Communication and social connection', 3,
     'Keeping in contact, exchanging information, social connection and cooperation, accessible to everyone.'),
    ('Autonomy and self-determination', 'Productive autonomy', 4,
     'The ability of individuals and communities to make, maintain, repair and reproduce the material means of meeting their own needs, with control over the knowledge, tools and resources required.'),
    ('Learning and competence', 'Learning, knowledge and creativity', 5,
     'Education, practical skills and know-how, experimentation and scientific enquiry, creative tools and the preservation of knowledge.');

UPDATE need_categories c SET name = r.new, layer = r.layer, scope = r.scope
FROM n13_rename r WHERE c.name = r.old AND c.track = 'need';

CREATE TEMP TABLE n13_retire (name TEXT PRIMARY KEY, successor TEXT, note TEXT NOT NULL);
INSERT INTO n13_retire VALUES
    ('Sleep and rest', 'Shelter, comfort and rest',
     'Merged into Shelter, comfort and rest: the conditions for sleep are bedding, temperature, quiet, darkness and ventilation.'),
    ('Community and participation', 'Communication and social connection',
     'Merged into Communication and social connection.'),
    ('Creativity and discovery', 'Learning, knowledge and creativity',
     'Merged into Learning, knowledge and creativity.'),
    ('Economic and livelihood security', NULL,
     'Not a need of its own: affordability is a consideration under every need. Its capability maps are archived and its projects filed under Information, computing and communications.'),
    ('Meaning and purposeful contribution', NULL,
     'An outcome of taking part, stated in the purpose of Applied Commons, with no engineering requirement of its own.');

UPDATE need_categories c
SET track = 'retired', layer = NULL,
    successor_id = (SELECT id FROM need_categories s WHERE s.name = r.successor),
    scope = 'Retired 2026-12-22 (needs consolidation). ' || r.note || ' Earlier scope: ' || c.scope
FROM n13_retire r WHERE c.name = r.name AND c.track = 'need';

-- A merged need and the need that takes its records.
CREATE TEMP TABLE n13_move AS
SELECT c.id AS old, c.successor_id AS new, c.name
FROM need_categories c JOIN n13_retire r ON r.name = c.name
WHERE c.track = 'retired' AND c.successor_id IS NOT NULL;

-- Capability maps of a merged need go to the need that takes it.
UPDATE needs n SET category_id = m.new, revision = nextval('graph_revision'), updated_at = NOW()
FROM n13_move m WHERE n.category_id = m.old;

-- A link made for a map follows the map's need; other links of a merged need go
-- to the need that takes it; one already there makes the old one redundant
-- (rejected, kept).
UPDATE capability_links l SET category_id = m.new, revision = nextval('graph_revision')
FROM n13_move m
WHERE l.category_id = m.old
  AND NOT EXISTS (SELECT 1 FROM capability_links d WHERE d.capability_id = l.capability_id
                  AND d.category_id = m.new AND COALESCE(d.need_id, 0) = COALESCE(l.need_id, 0));
UPDATE capability_links l SET status = 'rejected', revision = nextval('graph_revision'),
    note = btrim(l.note || ' Duplicate after the needs consolidation of 2026-12-22.')
FROM n13_move m WHERE l.category_id = m.old AND l.status <> 'rejected';

-- The library's reconciled links to a retired need: to the need that takes it,
-- or rejected where none does.
UPDATE library_links l SET target_id = m.new,
    note = btrim(COALESCE(l.note, '') || ' Moved from ' || m.name || ' by the needs consolidation of 2026-12-22.')
FROM n13_move m
WHERE l.target_type = 'category' AND l.target_id = m.old AND l.status <> 'rejected'
  AND NOT EXISTS (SELECT 1 FROM library_links d WHERE d.record_id = l.record_id
                  AND d.target_type = 'category' AND d.target_id = m.new);
UPDATE library_links l SET status = 'rejected', decided_by = 'needs consolidation 2026-12-22',
    decided_at = NOW(), note = btrim(COALESCE(l.note, '') || ' Its need was retired by the needs consolidation of 2026-12-22 (was ' || l.status || ').')
FROM need_categories c JOIN n13_retire r ON r.name = c.name
WHERE l.target_type = 'category' AND c.id = l.target_id AND c.track = 'retired' AND l.status <> 'rejected';

-- Projects: the earlier primary need is kept as a listing, then the project
-- goes to the need that takes it (finance software to the information domain).
INSERT INTO project_categories (project_id, category_id, reason)
SELECT p.id, p.category_id, 'primary category before the needs consolidation of 2026-12-22'
FROM projects p JOIN need_categories c ON c.id = p.category_id JOIN n13_retire r ON r.name = c.name
WHERE c.track = 'retired'
ON CONFLICT DO NOTHING;

CREATE TEMP TABLE n13_dest (project_id BIGINT PRIMARY KEY, new BIGINT NOT NULL);
INSERT INTO n13_dest SELECT p.id, m.new FROM projects p JOIN n13_move m ON m.old = p.category_id;
INSERT INTO n13_dest
SELECT p.id, d.id FROM projects p
JOIN need_categories c ON c.id = p.category_id AND c.name = 'Economic and livelihood security' AND c.track = 'retired'
JOIN need_categories d ON d.name = 'Information, computing and communications'
ON CONFLICT DO NOTHING;

-- A merged duplicate named like a record moving into its category gives up
-- that listing (kept in project_categories); a live record never does, so a
-- clash with one stops the migration.
INSERT INTO project_categories (project_id, category_id, reason)
SELECT q.id, q.category_id, 'primary category before the needs consolidation of 2026-12-22'
FROM n13_dest d JOIN projects p ON p.id = d.project_id
JOIN projects q ON q.category_id = d.new AND lower(q.name) = lower(p.name) AND q.id <> p.id
WHERE q.status = 'merged'
ON CONFLICT DO NOTHING;
UPDATE projects q SET category_id = NULL
FROM n13_dest d JOIN projects p ON p.id = d.project_id
WHERE q.category_id = d.new AND lower(q.name) = lower(p.name) AND q.id <> p.id AND q.status = 'merged';

UPDATE projects p SET category_id = d.new FROM n13_dest d WHERE d.project_id = p.id;

-- A listing under a merged need also lists the project under the need that
-- takes it (not where it already is).
INSERT INTO project_categories (project_id, category_id, reason)
SELECT pc.project_id, m.new, 'listed under ' || m.name || ' before the needs consolidation of 2026-12-22'
FROM project_categories pc JOIN n13_move m ON m.old = pc.category_id
JOIN projects p ON p.id = pc.project_id
WHERE p.category_id IS DISTINCT FROM m.new
ON CONFLICT DO NOTHING;

-- Need names in map text and in the needs a project serves, by their new
-- names (a retired need with no successor is dropped from the list).
CREATE TEMP TABLE n13_names (old TEXT PRIMARY KEY, new TEXT);
INSERT INTO n13_names SELECT old, new FROM n13_rename;
INSERT INTO n13_names SELECT name, successor FROM n13_retire;

CREATE OR REPLACE FUNCTION pg_temp.n13_list(a jsonb) RETURNS jsonb LANGUAGE sql AS $$
    SELECT COALESCE(jsonb_agg(to_jsonb(v) ORDER BY o), '[]'::jsonb) FROM (
        SELECT DISTINCT ON (v) v, o FROM (
            SELECT COALESCE(t.new, e.s) AS v, e.o
            FROM jsonb_array_elements_text(a) WITH ORDINALITY e(s, o)
            LEFT JOIN n13_names t ON t.old = e.s
            WHERE t.old IS NULL OR t.new IS NOT NULL) x
        ORDER BY v, o) y
$$;

UPDATE needs n SET map = jsonb_set(n.map, '{also_serves}', pg_temp.n13_list(n.map->'also_serves')),
    revision = nextval('graph_revision'), updated_at = NOW()
WHERE jsonb_typeof(n.map->'also_serves') = 'array'
  AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(n.map->'also_serves') s
              JOIN n13_names t ON t.old = s);
UPDATE projects p SET serves = pg_temp.n13_list(p.serves)
WHERE jsonb_typeof(p.serves) = 'array'
  AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(p.serves) s JOIN n13_names t ON t.old = s);

-- Map text that names its need says the new name.
UPDATE needs n SET map = jsonb_set(n.map, '{primary}', to_jsonb(t.new)),
    revision = nextval('graph_revision'), updated_at = NOW()
FROM (VALUES
    ('Manufacturing and fabrication; serves autonomy and self-determination',
     'Manufacturing and fabrication; serves productive autonomy'),
    ('Relationships and communication; warnings and emergency contact',
     'Communication and social connection; warnings and emergency contact'),
    ('Shelter and thermal comfort', 'Shelter, comfort and rest')) AS t(old, new)
WHERE n.map->>'primary' = t.old;

-- Work queued for a retired need stops.
UPDATE jobs j SET status = 'cancelled', completed_at = NOW(),
    error = 'Stopped by the needs consolidation of 2026-12-22: the need was retired.'
FROM need_categories c JOIN n13_retire r ON r.name = c.name
WHERE j.status = 'queued' AND j.input->>'category_id' = c.id::text AND c.track = 'retired';

-- Archive, once: the capability maps of Economic and livelihood security, the
-- capabilities on no other live map, their technologies and designs, and the
-- links and dependencies that end at them.
CREATE TEMP TABLE n13_maps AS
SELECT n.id FROM needs n JOIN need_categories c ON c.id = n.category_id
WHERE c.name = 'Economic and livelihood security' AND n.status <> 'rejected'
  AND EXISTS (SELECT 1 FROM n13_first);

CREATE TEMP TABLE n13_caps AS
SELECT DISTINCT l.capability_id AS id
FROM capability_links l JOIN n13_maps m ON m.id = l.need_id
WHERE l.status = 'active'
  AND NOT EXISTS (SELECT 1 FROM capability_links o JOIN needs n ON n.id = o.need_id
                  WHERE o.capability_id = l.capability_id AND o.status = 'active'
                    AND n.status <> 'rejected' AND n.id NOT IN (SELECT id FROM n13_maps));

CREATE TEMP TABLE n13_impls AS
SELECT i.id FROM implementations i JOIN n13_caps c ON c.id = i.capability_id WHERE i.status <> 'rejected';

UPDATE needs n SET
    decision_note = 'Archived 2026-12-22 (needs consolidation): Economic and livelihood security is no longer a need of its own; its capability maps are left to interested contributors. Previous decision ('
        || n.status || ', ' || COALESCE(n.decided_by, 'unrecorded') || ', '
        || COALESCE(to_char(n.decided_at, 'YYYY-MM-DD'), 'undated') || '): ' || COALESCE(n.decision_note, ''),
    status = 'rejected', decided_by = 'maintainer (needs consolidation 2026-12-22)', decided_at = NOW(),
    revision = nextval('graph_revision'), updated_at = NOW()
FROM n13_maps m WHERE n.id = m.id;

UPDATE capabilities c SET
    decision_note = 'Superseded 2026-12-22 (needs consolidation): archived with the capability maps of Economic and livelihood security, the only maps it was on. Previous decision ('
        || c.status || ', ' || COALESCE(c.decided_by, 'unrecorded') || ', '
        || COALESCE(to_char(c.decided_at, 'YYYY-MM-DD'), 'undated') || '): ' || COALESCE(c.decision_note, ''),
    status = 'rejected', decided_by = 'maintainer (needs consolidation 2026-12-22)', decided_at = NOW(),
    revision = nextval('graph_revision'), updated_at = NOW()
FROM n13_caps x WHERE c.id = x.id AND c.status <> 'rejected';

UPDATE implementations i SET
    decision_note = 'Archived 2026-12-22 (needs consolidation): its capability was archived with the capability maps of Economic and livelihood security. Previous decision ('
        || i.status || ', ' || COALESCE(i.decided_by, 'unrecorded') || ', '
        || COALESCE(to_char(i.decided_at, 'YYYY-MM-DD'), 'undated') || '): ' || COALESCE(i.decision_note, ''),
    status = 'rejected', decided_by = 'maintainer (needs consolidation 2026-12-22)', decided_at = NOW(),
    revision = nextval('graph_revision'), updated_at = NOW()
FROM n13_impls x WHERE i.id = x.id;

UPDATE capability_links l SET status = 'rejected', revision = nextval('graph_revision'),
    note = btrim(l.note || ' Archived by the needs consolidation of 2026-12-22.')
WHERE l.status = 'active'
  AND (l.need_id IN (SELECT id FROM n13_maps) OR l.capability_id IN (SELECT id FROM n13_caps));

UPDATE capability_dependencies d SET status = 'rejected', revision = nextval('graph_revision'),
    note = btrim(COALESCE(d.note, '') || ' Archived by the needs consolidation of 2026-12-22.')
WHERE d.status = 'active'
  AND (d.capability_id IN (SELECT id FROM n13_caps) OR d.requires_id IN (SELECT id FROM n13_caps));

UPDATE library_links l SET status = 'rejected', decided_by = 'needs consolidation 2026-12-22',
    decided_at = NOW(), note = btrim(COALESCE(l.note, '') || ' Its target was archived by the needs consolidation of 2026-12-22 (was ' || l.status || ').')
WHERE l.status <> 'rejected'
  AND ((l.target_type = 'capability' AND l.target_id IN (SELECT id FROM n13_caps))
    OR (l.target_type = 'implementation' AND l.target_id IN (SELECT id FROM n13_impls)));

UPDATE jobs j SET status = 'cancelled', completed_at = NOW(),
    error = 'Stopped by the needs consolidation of 2026-12-22: its capability was archived.'
FROM capabilities c JOIN n13_caps x ON x.id = c.id
WHERE j.status = 'queued'
  AND (j.input->'capability'->>'code' = c.code OR j.input->>'capability' = c.code);

DROP FUNCTION pg_temp.n13_list(jsonb);
DROP TABLE n13_first, n13_rename, n13_retire, n13_move, n13_dest, n13_names, n13_maps, n13_caps, n13_impls;
COMMIT;
